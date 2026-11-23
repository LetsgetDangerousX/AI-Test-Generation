"""Cross-run analysis tests using synthetic records, never generated code."""

import json

import pandas as pd
import pytest
from scripts.analyze_results import comparison_summary, main


@pytest.fixture
def runs(tmp_path):
    paths = []
    for name, kills in [
        ("sonnet", [[], ["m1"], ["m1"]]),
        ("haiku", [[], ["m2"], ["m1", "m2"]]),
    ]:
        path = tmp_path / name
        raw = path / "raw" / "b"
        raw.mkdir(parents=True)
        (raw / "mutants.json").write_text(
            json.dumps(
                [
                    {"id": "m1", "source": "first mutant"},
                    {"id": "m2", "source": "second mutant"},
                ]
            )
        )
        rows = []
        for i, killed in enumerate(kills):
            rows.append(
                {
                    "benchmark": "b",
                    "approach": "manual" if i == 0 else "llm",
                    "rep": 0,
                    "attempt": max(0, i - 1),
                    "is_final": i != 1,
                    "model": name if i else None,
                    "validity": 1.0,
                    "line_coverage": 0.75,
                    "branch_coverage": 0.5,
                    "detected": i > 0,
                    "mutants_total": 2,
                    "mutation_score": len(killed) / 2,
                    "killed_mutants": killed,
                    "measured_mutants": ["m1", "m2"],
                    "cum_input_tokens": 10 * i,
                    "cum_output_tokens": 5 * i,
                    "cum_cost_usd": 0.01 * i,
                    "cum_llm_seconds": float(i),
                }
            )
        (path / "records.jsonl").write_text(
            "".join(json.dumps(row) + "\n" for row in rows)
        )
        paths.append(path)
    return paths


def rewrite_records(path, change):
    records = path / "records.jsonl"
    rows = [json.loads(line) for line in records.read_text().splitlines()]
    change(rows)
    records.write_text("".join(json.dumps(row) + "\n" for row in rows))


def test_comparison_uses_one_killable_pool_across_runs(runs):
    summary = comparison_summary(runs).set_index(["run", "approach"])
    assert len(summary) == 6
    assert summary.loc[("sonnet", "one_shot"), "relative_mutation_score"] == 0.5
    assert summary.loc[("haiku", "one_shot"), "relative_mutation_score"] == 0.5
    assert summary.loc[("haiku", "iterative"), "relative_mutation_score"] == 1.0
    assert summary.loc[("sonnet", "manual"), "detection_rate"] == 0.0
    assert summary.loc[("sonnet", "iterative"), "n_suites"] == 1
    assert summary.loc[("haiku", "manual"), "model"] == "haiku"


def test_comparison_handles_legacy_and_unmeasured_mutants(runs):
    def legacy(rows):
        for row in rows:
            row.pop("measured_mutants")

    def partially_measured(rows):
        rows[1]["measured_mutants"] = ["m2"]
        rows[1]["mutants_total"] = 1

    rewrite_records(runs[0], legacy)
    rewrite_records(runs[1], partially_measured)
    summary = comparison_summary(runs).set_index(["run", "approach"])
    assert summary.loc[("sonnet", "one_shot"), "relative_mutation_score"] == 0.5
    assert summary.loc[("haiku", "one_shot"), "relative_mutation_score"] == 1.0

    def unknown_measurement(rows):
        rows[1].pop("measured_mutants")

    rewrite_records(runs[1], unknown_measurement)
    summary = comparison_summary(runs).set_index(["run", "approach"])
    assert pd.isna(summary.loc[("haiku", "one_shot"), "relative_mutation_score"])


def test_comparison_rejects_different_mutant_sources(runs):
    path = runs[1] / "raw" / "b" / "mutants.json"
    mutants = json.loads(path.read_text())
    mutants[0]["source"] = "different mutant with the same id"
    path.write_text(json.dumps(mutants))
    with pytest.raises(ValueError, match="mutant.*b"):
        comparison_summary(runs)


def test_comparison_rejects_unmatched_or_duplicate_suites(runs):
    rewrite_records(runs[1], lambda rows: rows.append(rows[0]))
    with pytest.raises(ValueError, match="duplicate"):
        comparison_summary(runs)
    rewrite_records(runs[1], lambda rows: rows.pop())
    rewrite_records(runs[1], lambda rows: rows.pop())
    with pytest.raises(ValueError, match="same.*suites"):
        comparison_summary(runs)


def test_comparison_cli_writes_table_and_figure(runs, tmp_path):
    out = tmp_path / "comparison"
    assert main([*(str(path) for path in runs), "--out", str(out)]) == 0
    table = pd.read_csv(out / "comparison.csv")
    assert len(table) == 6
    assert set(table["run"]) == {"sonnet", "haiku"}
    assert "relative_mutation_score" in (out / "comparison.md").read_text()
    assert (out / "fig_comparison.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_single_run_cli_keeps_existing_outputs(runs):
    assert main([str(runs[0]), "--no-figures"]) == 0
    out = runs[0] / "analysis"
    summary = pd.read_csv(out / "summary.csv").set_index("approach")
    assert summary.loc["one_shot", "relative_mutation_score"] == 1.0
    assert (out / "paired.md").is_file()
    assert (out / "cost.csv").is_file()
