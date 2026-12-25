# AI Agent Reliability Lab

**A small, executable fault-injection lab for agent orchestration.**

A tool call can succeed while its response is lost, a request can hang, and an agent can accidentally repeat a state-changing action. A chatbot demo does not expose these failure modes. This project turns them into reproducible tests, with explicit correctness invariants and redacted telemetry.

**Offline by design.** Python 3.11+, standard library only. No model weights, API keys, provider charges, network service, or MCP server required. The simulated transport is MCP-inspired, not MCP protocol conformance.

## Start the lab

~~~bash
cd reliability-lab
python agentlab.py                    # 14 JSON scenario records
python -m unittest -v                 # 22 regression tests
python benchmark.py --repeat 10        # 140 repeated invariant checks
~~~

The demo prints outcomes, handler attempts, committed effects, cancellation observations and structured events. The benchmark checks expected behavior on every iteration before reporting timings; exit status is nonzero on an invariant failure.

## Architecture

~~~mermaid
flowchart LR
    Model[Scripted model transport] --> Validate[Validate action and arguments]
    Validate --> Gate{Call ID already seen?}
    Gate -->|Same fingerprint| Cache[Replay cached result]
    Gate -->|Different fingerprint| Stop[Reject conflict]
    Gate -->|New call| Tool[Allowlisted tool]
    Tool --> Deadline[Deadline and bounded retry policy]
    Deadline --> Store[Idempotent inventory simulator]
    Store --> Observe[Tool observation]
    Cache --> Observe
    Observe --> Model
    Deadline --> Trace[Redacted telemetry]
~~~

The simulator reserves quantities from fictional inventory. It records one result per idempotency key; the effect and receipt are stored together without an intervening await. Every run starts with a unique namespace for its tool-call keys. The agent rejects reused IDs with changed tool names or arguments. Successful and terminal failed calls are both cached to prevent the model from repeating an uncertain side effect.

## Fault matrix

| Scenario | Required observed behavior |
| --- | --- |
| Normal | One handler attempt and one committed effect |
| Transient error | Retry within budget, one committed effect |
| Lost acknowledgment | Retry with same key, two attempts, one effect |
| Unsafe lost acknowledgment | Do not retry; repeated model call returns cached uncertainty |
| Duplicate call | Replay the stored result, no second handler invocation |
| Conflicting ID | Reject before invoking the altered operation |
| Tool timeout | Cancel two bounded attempts; no effect |
| Model timeout | Cancel stalled transport before any tool call |
| Invalid model action | Reject malformed response before execution |
| Invalid arguments | Reject before handler; bool is not an integer quantity |
| Unknown tool | Reject outside allowlist |
| Invalid tool result | Reject non-finite JSON result |
| Permanent tool exception | Redact raw exception; no automatic retry |
| Turn budget exceeded | Stop repeated agent loop |

In the demo, completed means the scripted agent reached a final message; **it does not assert the tool succeeded**. Inspect last_tool_error and events. Invalid actions, conflicts and timeouts are explicit terminal/error outcomes rather than fabricated model success.

## What is measured

[Local verification report](RESULTS.md). The timings are illustrative only: cooperative asyncio mocks, synthetic inventory and an intentionally configured 20 ms tool deadline / 100 ms model deadline. They do not measure LLM inference, provider availability, real-user performance, or production throughput.

## Extend it

1. Add a scenario to SCENARIOS and the expected outcomes in test_agentlab.py.
2. Introduce a new tool through the Tool contract, including a strict argument validator.
3. Set replay_safe only for read-only operations or an adapter that atomically commits the business effect and deduplicates the idempotency key.
4. Confirm the new scenario fails on the buggy behavior, then passes in the corrected runner.
5. Keep local regression tests and the repeatable benchmark dependency-free.

## Limits and responsible use

This is an educational reliability harness, not a production agent framework. Real deployments need provider-specific adapters and validation, durable transactional idempotency, tenant isolation, persisted session identifiers, total run deadlines, rate limits, admission control, cancellation-aware transports, and monitoring. Non-cooperative async handlers may not honor deadlines. A timed-out non-idempotent action remains unknown until reconciled; the harness does not automatically repeat it. No real payment or inventory API is invoked, and no customer data is present.

Built with AI assistance. Verification and limitations are documented so reviewers can reproduce the evidence.
