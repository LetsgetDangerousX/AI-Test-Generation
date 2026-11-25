"""Tests for the benchmark loader and experiment orchestration (all fakes)."""

import json
from dataclasses import replace

from test_agent.agent.llm import FakeLLMClient
from test_agent.benchmarks import load_benchmarks
from test_agent.config.settings import Settings
from test_agent.experiment import run_llm, run_manual

from .fakes import FakeRunner, outcomes

GOOD = "```python\nfrom gcd import gcd\ndef test_a():\n    assert gcd(4, 6) == 2\n```"


def test_all_quixbugs_benchmarks_load():
    benches = load_benchmarks()
    assert len(benches) == 40
    for b in benches:
        assert b.correct_source != b.buggy_source
        assert any(f.startswith("test_") for f in b.manual_test_files)
    graph = next(b for b in benches if b.name == "breadth_first_search")
    assert "node.py" in graph.support_files


def test_buggy_version_never_reaches_the_feedback_loop(tmp_path):
    (bench,) = load_benchmarks(names=["gcd"])

    def decide(ws):
        is_buggy = ws.module_source == bench.buggy_source
        return outcomes(a="failed" if is_buggy else "passed")

    runner = FakeRunner(decide, coverage=None)  # incomplete coverage -> revisions
    llm = FakeLLMClient([GOOD, GOOD])
    records = run_llm(
        llm, runner, bench, 0, Settings(max_revision_attempts=1), tmp_path
    )

    # Revision prompts come only from correct-version runs.
    assert all(bench.buggy_source not in prompt for _, prompt in llm.calls)
    assert [r["attempt"] for r in records] == [0, 1]
    assert [r["is_final"] for r in records] == [False, True]
    assert all(r["detected"] is True for r in records)
    assert (tmp_path / "gcd" / "rep0" / "attempt1_tests.py").exists()
    saved = json.loads((tmp_path / "gcd" / "rep0" / "attempt0.json").read_text())
    assert saved["buggy"]["outcomes"][0]["outcome"] == "failed"


def test_manual_baseline_uses_same_evaluation(tmp_path):
    (bench,) = load_benchmarks(names=["gcd"])
    runner = FakeRunner(lambda ws: outcomes(a="passed"))
    (record,) = run_manual(runner, bench, tmp_path)
    assert record["approach"] == "manual" and record["detected"] is False
    assert runner.calls[0][0].test_files == bench.manual_test_files


def test_mutants_only_for_first_and_final_attempts(tmp_path):
    from test_agent.mutation import generate_mutants

    (bench,) = load_benchmarks(names=["gcd"])
    mutants = generate_mutants(bench.correct_source, 3, 42)
    runner = FakeRunner(lambda ws: outcomes(a="passed"), coverage=None)
    llm = FakeLLMClient([GOOD, GOOD, GOOD])
    records = run_llm(
        llm, runner, bench, 0, Settings(max_revision_attempts=2), tmp_path, mutants
    )
    scores = [r["mutation_score"] for r in records]
    assert scores[0] == 0.0 and scores[2] == 0.0  # all mutants survive here
    assert scores[1] is None


def test_unpriced_completions_keep_unknown_cost_and_native_usage(tmp_path):
    class UnpricedClient(FakeLLMClient):
        def complete(self, system, prompt):
            return replace(
                super().complete(system, prompt),
                cost_usd=None,
                premium_requests=1.0,
                nano_aiu=2_000_000_000,
            )

    (bench,) = load_benchmarks(names=["gcd"])
    records = run_llm(
        UnpricedClient([GOOD, GOOD]),
        FakeRunner(lambda ws: outcomes(a="passed"), coverage=None),
        bench,
        0,
        Settings(max_revision_attempts=1),
        tmp_path,
    )
    assert len(records) == 2
    assert all(r["cost_usd"] is None and r["cum_cost_usd"] is None for r in records)
    assert all(r["premium_requests"] == 1.0 for r in records)
    raw = json.loads((tmp_path / "gcd" / "rep0" / "attempt1.json").read_text())
    assert raw["response"]["cost_usd"] is None
    assert raw["response"]["nano_aiu"] == 2_000_000_000
