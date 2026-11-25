"""Experiment orchestration: produce suites with each approach and measure them.

    * manual (Baseline A): the QuixBugs tests, run once per benchmark.
    * llm: the feedback loop. Attempt 0 is the one-shot suite (Baseline B);
      the last attempt is the iterative suite (Experimental). Both come from
      the same run, so the comparison is paired.

Every suite, whatever its approach, goes through ``evaluate`` (the same
sandbox runs and the same metrics). Buggy versions are only used here, after
generation has finished. So are mutants (``test_agent.mutation``), which are
run for the manual suite and for the one-shot and final iterative suites.
"""

import json
from dataclasses import asdict
from pathlib import Path

from test_agent.agent.feedback_loop import Attempt, LoopResult, run_feedback_loop
from test_agent.agent.llm import LLMClient
from test_agent.analyzer.code_analyzer import analyze_source
from test_agent.benchmarks import Benchmark
from test_agent.config.settings import Settings
from test_agent.evaluation.metrics import SuiteMetrics, compute_metrics
from test_agent.execution.suite_run import (
    SuiteRun,
    run_full,
    run_mutants,
    run_on_correct,
)
from test_agent.execution.test_runner import RunResult, SandboxRunner, Workspace
from test_agent.mutation import Mutant


def evaluate(
    runner: SandboxRunner,
    bench: Benchmark,
    test_files: dict[str, str],
    mutants: list[Mutant] | None = None,
    mutation_workers: int = 4,
) -> tuple[SuiteMetrics, SuiteRun]:
    """Run a suite on the correct and buggy versions (and mutants, if given)."""
    run = run_full(
        runner, bench.workspace(test_files), bench.workspace(test_files, buggy=True)
    )
    kills = None
    if mutants:
        kills = run_mutants(
            runner,
            lambda source: Workspace(
                bench.name, source, test_files, bench.support_files
            ),
            run.valid_ids,
            {m.id: m.source for m in mutants},
            mutation_workers,
        )
    return compute_metrics(run, kills), run


def _run_dump(result: RunResult | None) -> dict | None:
    if result is None:
        return None
    data = asdict(result)
    data["outcomes"] = [asdict(o) for o in result.outcomes]
    return data


def save_raw(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str))


def run_manual(
    runner: SandboxRunner,
    bench: Benchmark,
    raw_dir: Path,
    mutants: list[Mutant] | None = None,
    mutation_workers: int = 4,
) -> list[dict]:
    """Baseline A: evaluate the QuixBugs tests."""
    metrics, run = evaluate(
        runner, bench, bench.manual_test_files, mutants, mutation_workers
    )
    save_raw(
        raw_dir / bench.name / "manual.json",
        {
            "correct": _run_dump(run.correct),
            "buggy": _run_dump(run.buggy),
            "coverage": asdict(run.coverage) if run.coverage else None,
        },
    )
    return [
        {
            "benchmark": bench.name,
            "approach": "manual",
            "rep": 0,
            "attempt": 0,
            "is_final": True,
            **metrics.to_record(),
        }
    ]


def run_llm(
    llm: LLMClient,
    runner: SandboxRunner,
    bench: Benchmark,
    rep: int,
    settings: Settings,
    raw_dir: Path,
    mutants: list[Mutant] | None = None,
) -> list[dict]:
    """Run the feedback loop, then evaluate every attempt (one record each).

    Mutants are run only for attempt 0 (one-shot) and the final attempt.
    """
    info = analyze_source(bench.correct_source, bench.name)
    loop: LoopResult = run_feedback_loop(
        llm,
        info,
        spec=bench.spec,
        support_files=bench.support_files,
        run_correct=lambda files: run_on_correct(runner, bench.workspace(files)),
        max_revisions=settings.max_revision_attempts,
        per_test_timeout=settings.per_test_timeout_seconds,
    )
    records = []
    cumulative_cost: float | None = 0.0
    cumulative = {
        "input_tokens": 0,
        "output_tokens": 0,
        "llm_seconds": 0.0,
    }
    for attempt in loop.attempts:
        with_mutants = attempt.index == 0 or attempt is loop.final
        metrics, run = evaluate(
            runner,
            bench,
            attempt.test_files,
            mutants if with_mutants else None,
            settings.mutation_workers,
        )
        resp = attempt.generation.response
        cumulative["input_tokens"] += resp.input_tokens
        cumulative["output_tokens"] += resp.output_tokens
        cumulative_cost = (
            cumulative_cost + resp.cost_usd
            if cumulative_cost is not None and resp.cost_usd is not None
            else None
        )
        cumulative["llm_seconds"] += resp.duration_seconds
        _save_attempt(raw_dir / bench.name / f"rep{rep}", attempt, run)
        records.append(
            {
                "benchmark": bench.name,
                "approach": "llm",
                "rep": rep,
                "attempt": attempt.index,
                "is_final": attempt is loop.final,
                "n_attempts": len(loop.attempts),
                "stop_reason": loop.stop_reason,
                "static_valid": attempt.validation.ok,
                "model": resp.model,
                "input_tokens": resp.input_tokens,
                "output_tokens": resp.output_tokens,
                "cost_usd": resp.cost_usd,
                "premium_requests": resp.premium_requests,
                "nano_aiu": resp.nano_aiu,
                "cum_cost_usd": cumulative_cost,
                **{f"cum_{k}": v for k, v in cumulative.items()},
                **metrics.to_record(),
            }
        )
    return records


def _save_attempt(directory: Path, attempt: Attempt, run: SuiteRun) -> None:
    gen = attempt.generation
    (directory).mkdir(parents=True, exist_ok=True)
    (directory / f"attempt{attempt.index}_tests.py").write_text(gen.test_source)
    save_raw(
        directory / f"attempt{attempt.index}.json",
        {
            "prompt": gen.prompt,
            "response": asdict(gen.response),
            "validation": asdict(attempt.validation),
            "correct": _run_dump(run.correct),
            "coverage": asdict(run.coverage) if run.coverage else None,
            "buggy": _run_dump(run.buggy),
        },
    )
