"""Tests for the metric definitions."""

import pandas as pd
import pytest

from test_agent.evaluation.metrics import compute_metrics, summarize
from test_agent.execution.suite_run import SuiteRun
from test_agent.execution.test_runner import Coverage

from .fakes import outcomes, result

COV = Coverage(10, 8, 4, 2)


def test_validity_coverage_and_detection():
    run = SuiteRun(
        correct=result(outcomes(a="passed", b="passed", c="failed", d="timeout")),
        coverage=COV,
        buggy=result(outcomes(a="passed", b="failed")),
    )
    m = compute_metrics(run)
    assert (m.total_tests, m.valid_tests, m.validity) == (4, 2, 0.5)
    assert (m.line_coverage, m.branch_coverage) == (0.8, 0.5)
    assert m.detected is True and m.tests_failing_on_buggy == 1
    assert m.outcome_counts == {"passed": 2, "failed": 1, "timeout": 1}


def test_not_detected_when_all_valid_tests_pass_on_buggy():
    run = SuiteRun(result(outcomes(a="passed")), COV, result(outcomes(a="passed")))
    assert compute_metrics(run).detected is False


def test_missing_test_on_buggy_counts_as_detection():
    # e.g. the buggy run crashed before reporting this test
    run = SuiteRun(
        result(outcomes(a="passed")), COV, result([], collection_errors=["boom"])
    )
    assert compute_metrics(run).detected is True


def test_no_valid_tests_means_zero_coverage_and_no_detection():
    run = SuiteRun(result(outcomes(a="failed")), None, None)
    m = compute_metrics(run)
    assert m.validity == 0.0 and m.line_coverage == 0.0 and m.detected is False


def test_collection_error_suite():
    m = compute_metrics(
        SuiteRun(result([], collection_errors=["SyntaxError"]), None, None)
    )
    assert m.collection_error and m.total_tests == 0 and m.validity == 0.0


def test_infrastructure_error_on_buggy_is_unmeasured():
    buggy = result([], sandbox_error="docker exited 125")
    assert (
        compute_metrics(SuiteRun(result(outcomes(a="passed")), COV, buggy)).detected
        is None
    )


def test_whole_run_timeout_on_buggy_is_detection():
    buggy = result([], sandbox_error="host timeout")
    buggy = buggy.__class__(**{**buggy.__dict__, "timed_out": True})
    assert (
        compute_metrics(SuiteRun(result(outcomes(a="passed")), COV, buggy)).detected
        is True
    )


def test_summarize_groups_and_handles_unmeasured():
    df = pd.DataFrame(
        [
            {
                "approach": "x",
                "validity": 1.0,
                "line_coverage": 1.0,
                "branch_coverage": 1.0,
                "detected": True,
            },
            {
                "approach": "x",
                "validity": 0.5,
                "line_coverage": 0.5,
                "branch_coverage": 0.0,
                "detected": None,
            },
            {
                "approach": "y",
                "validity": 0.0,
                "line_coverage": 0.0,
                "branch_coverage": 0.0,
                "detected": False,
            },
        ]
    )
    s = summarize(df, ["approach"]).set_index("approach")
    assert s.loc["x", "validity"] == pytest.approx(0.75)
    assert s.loc["x", "detection_rate"] == 1.0  # the None row is excluded
    assert s.loc["x", "n_unmeasured"] == 1 and s.loc["x", "n_suites"] == 2
    assert s.loc["y", "detection_rate"] == 0.0
