"""Running one test suite the same way for every approach.

``run_on_correct`` is all the feedback loop is allowed to see.
``run_full`` adds the buggy version and is used only for final measurement,
so buggy behaviour never leaks into test generation.
"""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from test_agent.execution.test_runner import (
    Coverage,
    RunResult,
    SandboxRunner,
    Workspace,
)


@dataclass(frozen=True)
class SuiteRun:
    """Sandbox results for one suite."""

    correct: RunResult  # every test, on the correct version
    coverage: Coverage | None  # valid tests only, on the correct version
    buggy: RunResult | None = None  # valid tests only, on the buggy version

    @property
    def valid_ids(self) -> list[str]:
        return self.correct.passed_ids


def run_on_correct(runner: SandboxRunner, correct: Workspace) -> SuiteRun:
    """Run all tests on the correct version, then measure the valid ones' coverage."""
    result = runner.run(correct)
    valid = result.passed_ids
    coverage = (
        runner.run(correct, select=valid, coverage=True).coverage if valid else None
    )
    return SuiteRun(result, coverage)


def run_full(runner: SandboxRunner, correct: Workspace, buggy: Workspace) -> SuiteRun:
    """``run_on_correct`` plus the valid tests on the buggy version."""
    on_correct = run_on_correct(runner, correct)
    valid = on_correct.valid_ids
    buggy_result = runner.run(buggy, select=valid) if valid else None
    return SuiteRun(on_correct.correct, on_correct.coverage, buggy_result)


def run_mutants(
    runner: SandboxRunner,
    workspace_for: Callable[[str], Workspace],
    valid_ids: list[str],
    mutants: dict[str, str],
    workers: int = 4,
) -> dict[str, bool | None]:
    """Run the valid tests on each mutant source. Returns mutant id -> killed.

    ``killed`` is True if any valid test does not pass, False if all pass, and
    None if the sandbox itself failed (neither killed nor survived).
    """
    if not valid_ids:
        return dict.fromkeys(mutants, False)

    def one(item: tuple[str, str]) -> tuple[str, bool | None]:
        mutant_id, source = item
        result = runner.run(workspace_for(source), select=valid_ids, exitfirst=True)
        if result.sandbox_error and not result.timed_out:
            return mutant_id, None
        passed = set(result.passed_ids)
        return mutant_id, any(v not in passed for v in valid_ids)

    with ThreadPoolExecutor(max(1, workers)) as pool:
        return dict(pool.map(one, mutants.items()))
