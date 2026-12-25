# Local verification report

Run date: 2026-12-25. Python 3.12.16. Standard library only; no provider or network calls.

- `unittest`: **22/22 passed** (0.208s observed).
- Demo: **14/14 scenario outputs** checked against expected outcomes.
- Benchmark: **140/140 scenario runs met every configured invariant** (14 scenarios, 10 repetitions each).

The source was compiled and executed in memory on a read-only environment; the checked-in CLI commands reproduce the same entry functions with a writable checkout. Hosted CI is defined separately; see the Actions checks for its actual status.

| Scenario (10 runs) | Invariant checks | Handler attempts | Committed effects | Cancellation observed | Median elapsed (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| conflict | 10 | 10 | 10 | 0 | 0.029 |
| duplicate | 10 | 10 | 10 | 0 | 0.036 |
| invalid_arguments | 10 | 0 | 0 | 0 | 0.027 |
| invalid_response | 10 | 0 | 0 | 0 | 0.014 |
| invalid_tool_result | 10 | 10 | 0 | 0 | 0.028 |
| lost_ack | 10 | 20 | 10 | 0 | 0.031 |
| model_timeout | 10 | 0 | 0 | 10 | 100.711 |
| normal | 10 | 10 | 10 | 0 | 0.049 |
| permanent_error | 10 | 10 | 0 | 0 | 0.024 |
| tool_timeout | 10 | 20 | 0 | 20 | 41.865 |
| transient | 10 | 20 | 10 | 0 | 0.05 |
| turn_limit | 10 | 10 | 10 | 0 | 0.666 |
| unknown_tool | 10 | 0 | 0 | 0 | 0.024 |
| unsafe_lost_ack | 10 | 10 | 10 | 0 | 0.051 |

**Interpretation:** the lost-ack case made 20 attempts but committed 10 effects across 10 independent runs; duplicate calls made only 10 attempts. Unsafe lost acknowledgments did not retry, and the error remained outcome_unknown. Timeout cases observed cooperative cancellation and zero business effects. These are synthetic regression invariants, not a real-provider performance/accuracy claim. Timing varies by host and configured timeout.
