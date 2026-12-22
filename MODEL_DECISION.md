# Model Decision Record

Copy into each project. Never fill unknown fields with guesses.

## Requirements and constraints
- Task:
- Evaluation cases and success threshold:
- Max cost and latency:
- Hardware:
- Data privacy / license:

## Candidate comparison

| Model ID and revision | Official card | License | Task/language fit | Weight size / runtime memory | Quality evidence | Latency/cost evidence | Risks |
|---|---|---|---|---|---|---|---|
| Baseline | | | | | | | |
| Small model | | | | | | | |
| Stronger model | | | | | | | |

## Decision
- Selected model and runtime:
- Why not the alternatives:
- Minimal reproducible command:
- What is verified vs estimated:
- Fallback when model fails:
- Review date / conditions for switching:

## Evaluation before deployment

Write representative inputs and expected behavior; include failures and edge cases. Measure the baseline with the same cases. For classification record accuracy/precision/recall and confusion matrix; for generation evaluate correctness and citation support; for retrieval use top-k recall; for agents measure valid tool use and task completion. Track p50/p95 latency, memory, and actual cost where relevant. Mark every failed test.
