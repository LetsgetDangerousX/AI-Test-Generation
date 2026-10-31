"""Run an experiment comparing testing strategies on the benchmark suite.

Status: placeholder. The experiment harness is not implemented and this script
produces no results.

Planned usage:
    python scripts/run_experiment.py --approach {manual,one_shot,iterative}

Planned behaviour:
    * Load settings (seed, limits, results directory).
    * For each benchmark in benchmarks/correct, obtain a test suite using the
      chosen approach (manual tests from benchmarks/manual_tests, one-shot LLM
      generation, or iterative generation with execution feedback).
    * Run each suite in the isolated runner against the correct implementation
      and every corresponding buggy implementation in benchmarks/buggy.
    * Write raw per-run records and aggregated metrics to the results directory.
"""

import argparse
import sys

APPROACHES = ("manual", "one_shot", "iterative")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--approach", choices=APPROACHES, required=True)
    args = parser.parse_args(argv)
    print(
        f"Experiment harness not implemented yet (approach={args.approach}).",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
