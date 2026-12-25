import asyncio
import json
import unittest

from agentlab import (
    Agent, FINAL, Inventory, Policy, SCENARIOS, ScriptedModel, Tool,
    call, scenario, summarize, valid_reservation,
)


EXPECTED = {
    # status, handler attempts, committed effects, cancellations, last tool error
    "normal": ("completed", 1, 1, 0, None),
    "transient": ("completed", 2, 1, 0, None),
    "lost_ack": ("completed", 2, 1, 0, None),
    "unsafe_lost_ack": ("completed", 1, 1, 0, "outcome_unknown"),
    "duplicate": ("completed", 1, 1, 0, None),
    "conflict": ("id_conflict", 1, 1, 0, None),
    "tool_timeout": ("completed", 2, 0, 2, "tool_timeout"),
    "invalid_response": ("protocol_error", 0, 0, 0, None),
    "invalid_arguments": ("completed", 0, 0, 0, "invalid_arguments"),
    "unknown_tool": ("completed", 0, 0, 0, "unknown_tool"),
    "invalid_tool_result": ("completed", 1, 0, 0, "invalid_tool_result"),
    "permanent_error": ("completed", 1, 0, 0, "tool_error"),
    "model_timeout": ("model_timeout", 0, 0, 1, None),
    "turn_limit": ("turn_limit", 1, 1, 0, None),
}


def assert_case(record):
    expected = EXPECTED[record["scenario"]]
    actual = tuple(record[k] for k in (
        "status", "attempts", "effects", "cancelled", "last_tool_error"
    ))
    if actual != expected:
        raise AssertionError(f"{record['scenario']}: expected {expected}, got {actual}")
    if record["stock"] != 10 - 2 * record["effects"]:
        raise AssertionError(f"{record['scenario']}: inventory invariant violated")


class ScenarioTests(unittest.IsolatedAsyncioTestCase):
    async def test_fixture_inventory_matches(self):
        self.assertEqual(set(EXPECTED), set(SCENARIOS))

    async def test_normal(self):
        assert_case(summarize("normal", await scenario("normal")))

    async def test_transient_retry(self):
        assert_case(summarize("transient", await scenario("transient")))

    async def test_lost_ack_exactly_once_in_simulator(self):
        result, inventory, model = await scenario("lost_ack")
        assert_case(summarize("lost_ack", (result, inventory, model)))
        self.assertEqual(result.tool_results[-1]["value"]["remaining"], 8)
        self.assertEqual(len(inventory.receipts), 1)

    async def test_unsafe_retry_refused_and_duplicate_does_not_restart(self):
        result, inventory, model = await scenario("unsafe_lost_ack")
        assert_case(summarize("unsafe_lost_ack", (result, inventory, model)))
        self.assertEqual(result.tool_results[0], result.tool_results[1])
        self.assertIn({"event": "retry_refused"}, result.events)

    async def test_duplicate_call_uses_cache(self):
        result, inventory, model = await scenario("duplicate")
        assert_case(summarize("duplicate", (result, inventory, model)))
        self.assertEqual(result.tool_results[0], result.tool_results[1])

    async def test_conflicting_id_is_blocked(self):
        assert_case(summarize("conflict", await scenario("conflict")))

    async def test_stalled_tool_is_cancelled_and_retry_is_bounded(self):
        assert_case(summarize("tool_timeout", await scenario("tool_timeout")))

    async def test_malformed_model_response(self):
        assert_case(summarize("invalid_response", await scenario("invalid_response")))

    async def test_arguments_validated_before_effect(self):
        assert_case(summarize("invalid_arguments", await scenario("invalid_arguments")))

    async def test_allowlist(self):
        assert_case(summarize("unknown_tool", await scenario("unknown_tool")))

    async def test_non_json_tool_result_fails(self):
        assert_case(summarize("invalid_tool_result", await scenario("invalid_tool_result")))

    async def test_permanent_error_never_retried_or_leaked(self):
        result, inv, model = await scenario("permanent_error")
        assert_case(summarize("permanent_error", (result, inv, model)))
        self.assertNotIn("secret-like", json.dumps(result.report()))

    async def test_model_timeout(self):
        assert_case(summarize("model_timeout", await scenario("model_timeout")))

    async def test_turn_budget(self):
        assert_case(summarize("turn_limit", await scenario("turn_limit")))

    async def test_next_model_turn_receives_tool_result(self):
        result, _, model = await scenario("normal")
        self.assertEqual(result.tool_results, model.observations)

    async def test_run_keys_isolate_independent_sessions(self):
        inv = Inventory()
        agent = Agent({"reserve": Tool(inv.reserve, valid_reservation, True)})
        await agent.run(ScriptedModel([call(), FINAL]))
        await agent.run(ScriptedModel([call(), FINAL]))
        self.assertEqual(inv.effects, 2)
        self.assertEqual(len(inv.receipts), 2)

    async def test_external_cancellation_propagates(self):
        started = asyncio.Event()
        cancelled = asyncio.Event()

        async def block(args, key):
            started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                cancelled.set()
                raise

        agent = Agent({"reserve": Tool(block, valid_reservation, True)},
                      Policy(tool_timeout=5))
        task = asyncio.create_task(agent.run(ScriptedModel([call(), FINAL])))
        await asyncio.wait_for(started.wait(), 1)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertTrue(cancelled.is_set())

    async def test_retry_budget_override(self):
        inv = Inventory("transient")
        agent = Agent({"reserve": Tool(inv.reserve, valid_reservation, True)},
                      Policy(max_attempts=1))
        result = await agent.run(ScriptedModel([call(), FINAL]))
        self.assertEqual(inv.invocations, 1)
        self.assertEqual(result.tool_results[-1]["error"], "temporary_failure")

    async def test_reject_non_finite_arguments(self):
        inv = Inventory()
        agent = Agent({"reserve": Tool(inv.reserve, valid_reservation, True)})
        result = await agent.run(ScriptedModel([call(qty=float("inf")), FINAL]))
        self.assertEqual(result.status, "protocol_error")
        self.assertEqual(inv.invocations, 0)

    async def test_public_report_excludes_raw_arguments_and_identifiers(self):
        inv = Inventory()
        marker = "private-order-123"
        result = await Agent({"reserve": Tool(inv.reserve, valid_reservation, True)}).run(
            ScriptedModel([call(call_id=marker), {"type": "final", "text": marker}])
        )
        report = json.dumps(result.report())
        self.assertNotIn(marker, report)
        self.assertNotIn("qty", report)
        self.assertNotIn("remaining", report)

    def test_policy_rejects_nonpositive_limits(self):
        for kwargs in ({"max_attempts": 0}, {"max_turns": 0}, {"tool_timeout": 0}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                Policy(**kwargs)


if __name__ == "__main__":
    unittest.main()
