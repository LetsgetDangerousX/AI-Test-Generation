"""Feedback loop: generate tests, run them, and revise them using the results.

Attempt 0 is the one-shot generation (Baseline B). Each later attempt sends
the previous tests plus execution feedback from the CORRECT implementation:
static validation errors, collection errors, tests that fail on correct code
(their expectations are wrong), and lines and branches the valid tests miss.
The loop stops early when every test passes and coverage is complete, or
after ``max_revisions`` revisions.
"""

from collections.abc import Callable
from dataclasses import dataclass

from test_agent.agent.llm import LLMClient, LLMError
from test_agent.agent.prompts import generation_prompt, revision_prompt
from test_agent.agent.test_generator import Generation, generate
from test_agent.agent.validator import ValidationResult, validate_test_source
from test_agent.analyzer.code_analyzer import ModuleInfo
from test_agent.execution.suite_run import SuiteRun

TEST_FILE = "test_generated.py"
MAX_FAILURES_SHOWN = 10
MAX_MESSAGE = 600


@dataclass(frozen=True)
class Attempt:
    """One generation and what running it on the correct version showed."""

    index: int
    generation: Generation
    validation: ValidationResult
    run: SuiteRun | None  # None when static validation failed

    @property
    def test_files(self) -> dict[str, str]:
        return {TEST_FILE: self.generation.test_source}


@dataclass(frozen=True)
class LoopResult:
    """All attempts and why the loop stopped."""

    attempts: list[Attempt]
    stop_reason: str

    @property
    def final(self) -> Attempt:
        return self.attempts[-1]


def is_complete(run: SuiteRun) -> bool:
    """Every test passes, there are tests, and coverage is 100%."""
    result = run.correct
    if result.timed_out or result.sandbox_error:
        return False
    if not result.outcomes or result.not_passed or result.collection_errors:
        return False
    cov = run.coverage
    return cov is not None and cov.line_rate == 1.0 and cov.branch_rate == 1.0


def format_feedback(
    validation: ValidationResult, run: SuiteRun | None, source: str
) -> str:
    """Turn validation and run results into feedback text for the LLM."""
    parts = []
    if validation.errors:
        parts.append(
            "Static check errors:\n" + "\n".join(f"- {e}" for e in validation.errors)
        )
    if run is None:
        return "\n\n".join(parts)

    result = run.correct
    if result.sandbox_error or result.timed_out:
        parts.append(
            "The whole test run did not finish (timed out or crashed). "
            "Make the tests faster and avoid huge inputs."
        )
    for err in result.collection_errors[:3]:
        parts.append(
            "Collection error (the file could not be loaded):\n" + err[-MAX_MESSAGE:]
        )

    passed = len(result.passed_ids)
    parts.append(f"Results: {passed} of {len(result.outcomes)} tests passed.")
    for o in result.not_passed[:MAX_FAILURES_SHOWN]:
        parts.append(f"- {o.nodeid}: {o.outcome.upper()}\n{o.message[-MAX_MESSAGE:]}")
    if len(result.not_passed) > MAX_FAILURES_SHOWN:
        parts.append(f"... and {len(result.not_passed) - MAX_FAILURES_SHOWN} more.")

    cov = run.coverage
    if cov is not None:
        parts.append(
            f"Coverage of the passing tests: {cov.line_rate:.0%} of lines, "
            f"{cov.branch_rate:.0%} of branches."
        )
        lines = source.splitlines()
        if cov.missing_lines:
            shown = "\n".join(
                f"{n:4d} | {lines[n - 1]}"
                for n in cov.missing_lines
                if 0 < n <= len(lines)
            )
            parts.append("Lines never executed by a passing test:\n" + shown)
        if cov.missing_branches:
            arcs = ", ".join(
                f"line {a} -> {'exit' if b < 0 else f'line {b}'}"
                for a, b in cov.missing_branches
            )
            parts.append("Branches never taken by a passing test: " + arcs)
    elif passed == 0:
        parts.append("No test passed, so no coverage was measured.")
    return "\n\n".join(parts)


def run_feedback_loop(
    llm: LLMClient,
    info: ModuleInfo,
    *,
    spec: str | None,
    support_files: dict[str, str],
    run_correct: Callable[[dict[str, str]], SuiteRun],
    max_revisions: int,
    per_test_timeout: int,
) -> LoopResult:
    """Generate tests and revise them up to ``max_revisions`` times.

    ``run_correct`` runs a dict of test files against the correct version only.
    """
    local = {p.removesuffix(".py") for p in support_files}
    attempts: list[Attempt] = []
    prompt = generation_prompt(info, spec, support_files, per_test_timeout)
    for index in range(max_revisions + 1):
        try:
            generation = generate(llm, prompt)
        except LLMError:
            if not attempts:
                raise
            return LoopResult(attempts, "llm_error")
        validation = validate_test_source(
            generation.test_source, info.module_name, local
        )
        run = (
            run_correct({TEST_FILE: generation.test_source}) if validation.ok else None
        )
        attempt = Attempt(index, generation, validation, run)
        attempts.append(attempt)

        if run is not None and is_complete(run):
            return LoopResult(attempts, "complete")
        if index == max_revisions:
            break
        feedback = format_feedback(validation, run, info.source)
        prompt = revision_prompt(
            info,
            spec,
            support_files,
            per_test_timeout,
            generation.test_source,
            feedback,
        )
    return LoopResult(attempts, "max_attempts")
