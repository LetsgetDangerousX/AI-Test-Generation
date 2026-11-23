"""Tests for resume safety: complete-job records and run fingerprints."""

import json

import pytest

from test_agent.run_state import (
    IncompatibleRunError,
    append_job,
    check_fingerprint,
    load_records,
    run_fingerprint,
    write_records,
)


def row(bench, attempt, is_final, approach="llm", rep=0):
    return {
        "benchmark": bench,
        "approach": approach,
        "rep": rep,
        "attempt": attempt,
        "is_final": is_final,
    }


def test_load_records_keeps_only_complete_jobs(tmp_path):
    path = tmp_path / "records.jsonl"
    append_job(path, [row("a", 0, False), row("a", 1, True)])
    append_job(path, [row("b", 0, False)])  # interrupted before its final row
    with open(path, "a") as f:
        f.write('{"benchmark": "c", "appr')  # write cut off by a crash
    rows, dropped = load_records(path)
    assert dropped
    assert [(r["benchmark"], r["attempt"]) for r in rows] == [("a", 0), ("a", 1)]
    write_records(path, rows)
    assert load_records(path) == (rows, False)


def test_load_records_missing_file(tmp_path):
    assert load_records(tmp_path / "none.jsonl") == ([], False)


def fp(**overrides):
    base = dict(
        settings_record={"llm_model": "m1", "random_seed": 42, "workers": 4},
        prompt_version="v1",
        prompts_source="prompt text",
        sandbox_image_id="sha256:abc",
        quixbugs_commit="c0ffee",
        benchmark_sources={"gcd": ["src"]},
        mutant_sources={"gcd": ["mutant"]},
    )
    base.update(overrides)
    return run_fingerprint(**base)


def test_fingerprint_ignores_non_result_settings():
    a = fp()
    b = fp(settings_record={"llm_model": "m1", "random_seed": 42, "workers": 8})
    assert a == b


def test_new_run_writes_fingerprint_and_resume_accepts_same(tmp_path):
    check_fingerprint(tmp_path, fp(), has_records=False)
    assert json.loads((tmp_path / "fingerprint.json").read_text()) == fp()
    check_fingerprint(tmp_path, fp(), has_records=True)


@pytest.mark.parametrize(
    "change",
    [
        {"settings_record": {"llm_model": "m2", "random_seed": 42}},
        {"settings_record": {"llm_model": "m1", "random_seed": 7}},
        {"prompts_source": "edited prompt"},
        {"sandbox_image_id": "sha256:def"},
        {"mutant_sources": {"gcd": ["other mutant"]}},
    ],
)
def test_resume_with_changed_configuration_is_refused(tmp_path, change):
    check_fingerprint(tmp_path, fp(), has_records=False)
    with pytest.raises(IncompatibleRunError, match="different configuration"):
        check_fingerprint(tmp_path, fp(**change), has_records=True)


def test_legacy_run_without_fingerprint_is_refused(tmp_path):
    with pytest.raises(IncompatibleRunError, match="no fingerprint"):
        check_fingerprint(tmp_path, fp(), has_records=True)
