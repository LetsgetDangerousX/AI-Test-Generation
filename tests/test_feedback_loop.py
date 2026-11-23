"""Tests for the feedback loop, with a fake LLM and a fake sandbox."""

import pytest

from test_agent.agent.feedback_loop import (
    format_feedback,
    is_complete,
    run_feedback_loop,
)
from test_agent.agent.llm import FakeLLMClient, LLMError
from test_agent.agent.validator import ValidationResult
from test_agent.analyzer.code_analyzer import analyze_source
from test_agent.execution.suite_run import SuiteRun
from test_agent.execution.test_runner import Coverage

from .fakes import FULL, outcomes, result

SOURCE = "def f(x):\n    if x:\n        return 1\n    return 0\n"
INFO = analyze_source(SOURCE, "f")
GOOD = "```python\nfrom f import f\ndef test_a():\n    assert f(1) == 1\n```"
BAD_SYNTAX = "```python\ndef test_a(:\n```"


def loop(responses, runs, max_revisions=3):
    llm = FakeLLMClient(responses)
    seen = []

    def run_correct(files):
        seen.append(files)
        return runs.pop(0)

    res = run_feedback_loop(
        llm,
        INFO,
        spec=None,
        support_files={},
        run_correct=run_correct,
        max_revisions=max_revisions,
        per_test_timeout=3,
    )
    return res, llm, seen


def test_stops_after_one_shot_when_complete():
    res, llm, _ = loop([GOOD], [SuiteRun(result(outcomes(a="passed")), FULL)])
    assert res.stop_reason == "complete" and len(res.attempts) == 1
    assert len(llm.calls) == 1


def test_revises_with_failure_and_coverage_feedback():
    partial = Coverage(4, 3, 2, 1, missing_lines=[4], missing_branches=[[2, 4]])
    runs = [
        SuiteRun(result(outcomes(a="passed", b="failed")), partial),
        SuiteRun(result(outcomes(a="passed", c="passed")), FULL),
    ]
    res, llm, _ = loop([GOOD, GOOD], runs)
    assert [a.index for a in res.attempts] == [0, 1]
    assert res.stop_reason == "complete"
    revision = llm.calls[1][1]
    assert "1 of 2 tests passed" in revision
    assert "test_generated.py::b: FAILED" in revision
    assert "   4 |     return 0" in revision
    assert "line 2 -> line 4" in revision


def test_static_failure_is_fed_back_without_running():
    res, llm, seen = loop(
        [BAD_SYNTAX, GOOD], [SuiteRun(result(outcomes(a="passed")), FULL)]
    )
    assert res.attempts[0].run is None
    assert len(seen) == 1  # only the valid attempt reached the sandbox
    assert "SyntaxError" in llm.calls[1][1]


def test_stops_at_max_revisions():
    runs = [SuiteRun(result(outcomes(a="failed")), None) for _ in range(3)]
    res, llm, _ = loop([GOOD] * 3, runs, max_revisions=2)
    assert res.stop_reason == "max_attempts" and len(res.attempts) == 3


def test_llm_error_after_first_attempt_keeps_attempts():
    runs = [SuiteRun(result(outcomes(a="failed")), None)]
    res, _, _ = loop([GOOD], runs)  # second call raises: no responses left
    assert res.stop_reason == "llm_error" and len(res.attempts) == 1


def test_llm_error_on_first_attempt_propagates():
    with pytest.raises(LLMError):
        loop([], [])


def test_is_complete_requires_tests_and_full_coverage():
    assert is_complete(SuiteRun(result(outcomes(a="passed")), FULL))
    assert not is_complete(SuiteRun(result([]), FULL))
    assert not is_complete(SuiteRun(result(outcomes(a="passed")), Coverage(2, 1, 0, 0)))


def test_format_feedback_reports_collection_errors():
    run = SuiteRun(
        result([], collection_errors=["test_generated.py: ImportError"]), None
    )
    text = format_feedback(ValidationResult(True), run, SOURCE)
    assert "ImportError" in text and "No test passed" in text


def test_timed_out_run_is_never_complete():
    timed_out = result(outcomes(a="passed"))
    timed_out = timed_out.__class__(**{**timed_out.__dict__, "timed_out": True})
    assert not is_complete(SuiteRun(timed_out, FULL))
    errored = result(outcomes(a="passed"), sandbox_error="docker exited 1")
    assert not is_complete(SuiteRun(errored, FULL))
