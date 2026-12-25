"""Repeat deterministic scenario assertions and summarize observed timings."""
import argparse
import asyncio
import json
import statistics
import time

from agentlab import SCENARIOS, scenario, summarize
from test_agentlab import assert_case


async def run(repetitions: int) -> dict:
    rows = {}
    for name in SCENARIOS:
        durations = []
        attempts = effects = cancellations = 0
        for _ in range(repetitions):
            start = time.perf_counter()
            record = summarize(name, await scenario(name))
            durations.append((time.perf_counter() - start) * 1000)
            assert_case(record)
            attempts += record["attempts"]
            effects += record["effects"]
            cancellations += record["cancelled"]
        rows[name] = {
            "invariants_passed": repetitions,
            "handler_attempts": attempts,
            "committed_effects": effects,
            "cancellation_observed": cancellations,
            "median_ms": round(statistics.median(durations), 3),
        }
    return {
        "scenario_count": len(rows),
        "repetitions": repetitions,
        "invariant_checks": len(rows) * repetitions,
        "results": rows,
        "scope": "synthetic, local, cooperative asyncio; no provider calls",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat", type=int, default=10)
    args = parser.parse_args()
    if not 1 <= args.repeat <= 1000:
        parser.error("--repeat must be 1 to 1000")
    print(json.dumps(asyncio.run(run(args.repeat)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
