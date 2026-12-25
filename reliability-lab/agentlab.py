"""Offline reliability harness for scripted agent and tool transports.

No provider SDK, network, or credentials. The simulator is cooperative under
asyncio cancellation; production transports need their own cancellation and
durable idempotency contracts.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import uuid
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable

Json = dict[str, Any]
Handler = Callable[[Json, str], Awaitable[Json]]
Validator = Callable[[Json], bool]
STALL = object()


class ProtocolError(ValueError):
    pass


class TransientError(RuntimeError):
    """Only this explicit transient error and deadlines are retryable."""


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def parse_action(raw: Any) -> Json:
    if not isinstance(raw, dict):
        raise ProtocolError("invalid_action")
    if raw.get("type") == "final":
        if set(raw) != {"type", "text"} or not isinstance(raw["text"], str):
            raise ProtocolError("invalid_final")
        if not raw["text"] or len(raw["text"]) > 4096:
            raise ProtocolError("invalid_final")
        return raw
    if set(raw) != {"type", "id", "tool", "arguments"} or raw.get("type") != "call":
        raise ProtocolError("invalid_action")
    if not all(isinstance(raw[k], str) and 0 < len(raw[k]) <= 128 for k in ("id", "tool")):
        raise ProtocolError("invalid_identifier")
    if not isinstance(raw["arguments"], dict):
        raise ProtocolError("invalid_arguments")
    try:
        if len(canonical(raw["arguments"])) > 16384:
            raise ProtocolError("arguments_too_large")
    except (TypeError, ValueError, OverflowError, RecursionError) as exc:
        raise ProtocolError("invalid_arguments") from exc
    return raw


@dataclass(frozen=True)
class Policy:
    model_timeout: float = 0.1
    tool_timeout: float = 0.02
    max_turns: int = 12
    max_attempts: int = 2
    retry_delay: float = 0

    def __post_init__(self) -> None:
        if min(self.model_timeout, self.tool_timeout) <= 0 or self.retry_delay < 0:
            raise ValueError("timeouts must be positive, delay nonnegative")
        if self.max_turns < 1 or self.max_attempts < 1:
            raise ValueError("limits must be positive")


@dataclass(frozen=True)
class Tool:
    handler: Handler
    validate: Validator
    # True only when the effect is read-only or the remote handler contract
    # atomically deduplicates this key with its side effect.
    replay_safe: bool = False


@dataclass
class Result:
    status: str
    turns: int
    events: list[Json] = field(default_factory=list)
    final: str | None = None
    tool_results: list[Json] = field(default_factory=list)

    def report(self) -> Json:
        """Telemetry excludes model text, raw arguments, ids and tool responses."""
        return {"status": self.status, "turns": self.turns, "events": self.events}


class ScriptedModel:
    def __init__(self, actions: list[Any]):
        self.actions = iter(actions)
        self.observations: list[Json] = []
        self.cancelled = 0

    async def next(self, observations: list[Json]) -> Any:
        self.observations = list(observations)
        try:
            action = next(self.actions)
        except StopIteration:
            raise ProtocolError("model_exhausted") from None
        if action is STALL:
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                self.cancelled += 1
                raise
        return action


class Agent:
    def __init__(self, tools: dict[str, Tool], policy: Policy = Policy()):
        self.tools = dict(tools)
        self.policy = policy

    async def run(self, model: ScriptedModel) -> Result:
        events: list[Json] = []
        observations: list[Json] = []
        # Scope call ids to an invocation. Production should persist across
        # restarts and namespace them by tenant/session.
        calls: dict[str, tuple[str, Json]] = {}
        run_id = uuid.uuid4().hex

        def event(kind: str, **fields: Any) -> None:
            events.append({"event": kind, **fields})

        def outcome(status: str, turn: int, final: str | None = None) -> Result:
            return Result(status, turn, events, final, observations)

        for turn in range(1, self.policy.max_turns + 1):
            try:
                raw = await asyncio.wait_for(model.next(observations), self.policy.model_timeout)
                action = parse_action(raw)
            except TimeoutError:
                event("model_timeout")
                return outcome("model_timeout", turn)
            except ProtocolError:
                event("invalid_model_response")
                return outcome("protocol_error", turn)
            except Exception:
                event("model_error")
                return outcome("model_error", turn)

            if action["type"] == "final":
                event("final")
                return outcome("completed", turn, action["text"])

            call_id, name, args = action["id"], action["tool"], action["arguments"]
            fingerprint = canonical([name, args])
            if call_id in calls:
                previous, result = calls[call_id]
                if previous != fingerprint:
                    event("id_conflict")
                    return outcome("id_conflict", turn)
                observations.append({"id": call_id, **result})
                event("call_replay")
                continue

            tool = self.tools.get(name)
            if tool is None:
                event("unknown_tool")
                result = {"ok": False, "error": "unknown_tool"}
            elif not tool.validate(args):
                event("invalid_tool_arguments")
                result = {"ok": False, "error": "invalid_arguments"}
            else:
                # Key is stable over retries but isolated to this run and call.
                # Production needs persisted session identities across restarts.
                key = hashlib.sha256(canonical([run_id, call_id, fingerprint]).encode()).hexdigest()
                result = await self._invoke(tool, args, key, event)
            # Cache terminal failures as well: a non-idempotent tool that
            # timed out must not be retriggered by repeated model messages.
            calls[call_id] = fingerprint, result
            observations.append({"id": call_id, **result})
        event("turn_limit")
        return outcome("turn_limit", self.policy.max_turns)

    async def _invoke(self, tool: Tool, args: Json, key: str, event: Callable[..., None]) -> Json:
        for attempt in range(1, self.policy.max_attempts + 1):
            event("tool_attempt", attempt=attempt)
            try:
                value = await asyncio.wait_for(tool.handler(args, key), self.policy.tool_timeout)
                if not isinstance(value, dict):
                    event("invalid_tool_result")
                    return {"ok": False, "error": "invalid_tool_result"}
                try:
                    canonical(value)
                except (ValueError, TypeError, RecursionError, OverflowError):
                    event("invalid_tool_result")
                    return {"ok": False, "error": "invalid_tool_result"}
                event("tool_success")
                return {"ok": True, "value": value}
            except TimeoutError:
                error = "tool_timeout"
            except TransientError:
                error = "temporary_failure"
            except Exception:
                # Never record arbitrary exception messages: they may contain credentials.
                event("tool_error")
                return {"ok": False, "error": "tool_error"}
            event(error)
            if not tool.replay_safe:
                event("retry_refused")
                return {"ok": False, "error": "outcome_unknown"}
            if attempt >= self.policy.max_attempts:
                event("retry_exhausted")
                return {"ok": False, "error": error}
            event("retry")
            if self.policy.retry_delay:
                await asyncio.sleep(self.policy.retry_delay)
        raise AssertionError("unreachable")


class Inventory:
    """In-memory idempotent backend; effect and result stored without awaits."""
    def __init__(self, mode: str = "normal") -> None:
        self.mode = mode
        self.invocations = 0
        self.effects = 0
        self.cancelled = 0
        self.stock = 10
        self.receipts: dict[str, Json] = {}

    async def reserve(self, args: Json, key: str) -> Json:
        self.invocations += 1
        if key in self.receipts:
            return self.receipts[key]
        if self.mode == "stall":
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                self.cancelled += 1
                raise
        if self.mode == "transient" and self.invocations == 1:
            raise TransientError("simulated transport interruption")
        if self.mode == "permanent":
            raise ValueError("simulated exception with secret-like text")
        if self.mode == "invalid":
            return {"qty": float("nan")}
        if args["qty"] > self.stock:
            return {"reserved": 0, "reason": "insufficient_stock"}
        receipt = {"reserved": args["qty"], "remaining": self.stock - args["qty"]}
        # Atomic in this cooperative single-threaded simulator.
        self.stock -= args["qty"]
        self.effects += 1
        self.receipts[key] = receipt
        if self.mode == "lost_ack" and self.invocations == 1:
            # Side effect happened, but reply did not make it back.
            raise TransientError("simulated lost acknowledgement")
        return receipt


def valid_reservation(args: Json) -> bool:
    return set(args) == {"qty"} and type(args["qty"]) is int and 1 <= args["qty"] <= 10


def call(call_id: str = "order-1", qty: Any = 2, tool: str = "reserve") -> Json:
    return {"type": "call", "id": call_id, "tool": tool, "arguments": {"qty": qty}}


FINAL = {"type": "final", "text": "Script complete"}


async def scenario(name: str) -> tuple[Result, Inventory, ScriptedModel]:
    cases = {
        "normal": ("normal", True, [call(), FINAL]),
        "transient": ("transient", True, [call(), FINAL]),
        "lost_ack": ("lost_ack", True, [call(), FINAL]),
        "unsafe_lost_ack": ("lost_ack", False, [call(), call(), FINAL]),
        "duplicate": ("normal", True, [call(), call(), FINAL]),
        "conflict": ("normal", True, [call(), call(qty=3), FINAL]),
        "tool_timeout": ("stall", True, [call(), FINAL]),
        "invalid_response": ("normal", True, [{"unexpected": True}]),
        "invalid_arguments": ("normal", True, [call(qty=True), FINAL]),
        "unknown_tool": ("normal", True, [call(tool="missing"), FINAL]),
        "invalid_tool_result": ("invalid", True, [call(), FINAL]),
        "permanent_error": ("permanent", True, [call(), FINAL]),
        "model_timeout": ("normal", True, [STALL]),
        "turn_limit": ("normal", True, [call()] * 12),
    }
    mode, replay_safe, actions = cases[name]
    inventory = Inventory(mode)
    model = ScriptedModel(actions)
    agent = Agent({"reserve": Tool(inventory.reserve, valid_reservation, replay_safe)})
    return await agent.run(model), inventory, model


SCENARIOS = (
    "normal", "transient", "lost_ack", "unsafe_lost_ack", "duplicate", "conflict",
    "tool_timeout", "invalid_response", "invalid_arguments", "unknown_tool",
    "invalid_tool_result", "permanent_error", "model_timeout", "turn_limit",
)


def summarize(name: str, output: tuple[Result, Inventory, ScriptedModel]) -> Json:
    result, inventory, model = output
    final_observation = result.tool_results[-1] if result.tool_results else {}
    return {
        "scenario": name,
        "status": result.status,
        "attempts": inventory.invocations,
        "effects": inventory.effects,
        "stock": inventory.stock,
        "cancelled": inventory.cancelled + model.cancelled,
        "last_tool_error": final_observation.get("error"),
        "events": result.events,
    }


async def demo() -> None:
    for name in SCENARIOS:
        print(json.dumps(summarize(name, await scenario(name)), sort_keys=True))


if __name__ == "__main__":
    asyncio.run(demo())
