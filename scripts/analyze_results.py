"""Turn a run's records.jsonl into tables and figures.

Usage:
    python scripts/analyze_results.py results/<run-id>
    python scripts/analyze_results.py results/sonnet results/haiku

Writes results/<run-id>/analysis/:
    summary.csv / summary.md        mean metrics per approach
    summary_by_rep.csv              per-repetition means (spread across reps)
    per_benchmark.csv               metrics per benchmark and approach
    by_attempt.csv                  metrics after k revisions (iteration curve)
    paired.md                       one-shot vs iterative, paired per suite
    cost.csv                        LLM calls, tokens, cost per approach
    fig_metrics.png, fig_attempts.png

Multiple runs write comparison.csv / comparison.md and fig_comparison.png
instead. They must contain the same benchmark/approach/repetition suites,
matching saved benchmark fingerprints, and identical mutant sources and IDs.
Runs without benchmark fingerprints require single-run analysis instead.
Relative mutation scores use one killable pool per benchmark across all
supplied runs, not a separate pool per model.

Approaches: manual = QuixBugs tests; one_shot = LLM attempt 0; iterative =
the last attempt of the same LLM run. This script reports numbers only; it
draws no conclusions.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import pandas as pd

from test_agent.evaluation.metrics import (
    METRIC_COLUMNS,
    relative_mutation_scores,
    summarize,
)

ORDER = ["manual", "one_shot", "iterative"]
COLORS = {"manual": "#2a78d6", "one_shot": "#eb6834", "iterative": "#1baf7a"}
LABELS = {
    "manual": "Manual (QuixBugs)",
    "one_shot": "One-shot LLM",
    "iterative": "Iterative LLM",
}
METRIC_LABELS = {
    "validity": "Test validity",
    "line_coverage": "Line coverage",
    "branch_coverage": "Branch coverage",
    "detection_rate": "Bug detection",
    "mutation_score": "Mutation score",
}
# Mutants run only for one-shot and final suites, so not in the attempt curve.
ATTEMPT_METRICS = [m for m in METRIC_COLUMNS if m != "mutation_score"]


def load(run_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(suites, llm_attempts): one row per evaluated suite per approach."""
    rows = [
        json.loads(line)
        for line in (run_dir / "records.jsonl").read_text().splitlines()
    ]
    df = pd.DataFrame(rows)
    llm = df[df.approach == "llm"].copy()
    manual = df[df.approach == "manual"].copy()
    one_shot = llm[llm.attempt == 0].assign(approach="one_shot")
    iterative = llm[llm.is_final.astype(bool)].assign(approach="iterative")
    suites = pd.concat([manual, one_shot, iterative], ignore_index=True)
    return suites, llm


def add_relative_mutation(suites: pd.DataFrame, run_dir: Path) -> None:
    """Add ``relative_mutation_score`` in place (see ``relative_mutation_scores``)."""
    if "killed_mutants" not in suites:
        return
    generated = {}
    for path in (run_dir / "raw").glob("*/mutants.json"):
        generated[path.parent.name] = [m["id"] for m in json.loads(path.read_text())]
    suites["relative_mutation_score"] = relative_mutation_scores(suites, generated)


def comparison_summary(run_dirs: list[Path]) -> pd.DataFrame:
    """Summarize fingerprint-matched runs with a shared mutant pool."""
    if len(run_dirs) < 2 or len({p.name for p in run_dirs}) != len(run_dirs):
        raise ValueError("Supply at least two run folders with distinct names.")
    frames = []
    cohort = None
    benchmarks_sha = None
    mutants: dict[str, dict[str, str]] = {}
    keys = ["benchmark", "approach", "rep"]
    for run_dir in run_dirs:
        try:
            fingerprint = json.loads((run_dir / "fingerprint.json").read_text())
        except FileNotFoundError as exc:
            raise ValueError(
                f"{run_dir}: multi-run comparison requires fingerprint.json. "
                "Analyze legacy runs individually or collect new fingerprinted runs."
            ) from exc
        current_sha = (
            fingerprint.get("benchmarks_sha") if isinstance(fingerprint, dict) else None
        )
        if not isinstance(current_sha, str) or not current_sha.strip():
            raise ValueError(
                f"{run_dir}: fingerprint.json requires a nonempty benchmarks_sha."
            )
        if benchmarks_sha is not None and current_sha != benchmarks_sha:
            raise ValueError(
                f"{run_dir}: benchmark fingerprints (benchmarks_sha) differ."
            )
        benchmarks_sha = current_sha
        suites, llm = load(run_dir)
        if suites.empty or suites.duplicated(keys).any():
            raise ValueError(f"{run_dir}: empty or duplicate suites.")
        current = set(suites[keys].itertuples(index=False, name=None))
        if cohort is not None and current != cohort:
            raise ValueError(
                f"{run_dir}: runs must contain the same benchmark/approach/rep suites."
            )
        cohort = current
        models = llm["model"].dropna().unique()
        if len(models) != 1:
            raise ValueError(f"{run_dir}: expected exactly one recorded LLM model.")
        for benchmark in suites.benchmark.unique():
            path = run_dir / "raw" / benchmark / "mutants.json"
            manifest = json.loads(path.read_text())
            sources = {m["id"]: m["source"] for m in manifest}
            if benchmark in mutants and sources != mutants[benchmark]:
                raise ValueError(
                    f"{run_dir}: mutant IDs/sources differ for {benchmark}."
                )
            mutants[benchmark] = sources
        frames.append(suites.assign(run=run_dir.name, model=models[0]))

    combined = pd.concat(frames, ignore_index=True)
    combined["relative_mutation_score"] = relative_mutation_scores(
        combined, {b: list(ms) for b, ms in mutants.items()}
    )
    groups = ["run", "model", "approach"]
    summary = summarize(combined, groups)
    relative = combined.groupby(groups)["relative_mutation_score"].agg(
        relative_mutation_score="mean",
        n_relative_mutation_unmeasured=lambda s: int(s.isna().sum()),
    )
    summary = summary.merge(relative, on=groups, validate="one_to_one")
    summary["run"] = pd.Categorical(summary["run"], [p.name for p in run_dirs])
    summary["approach"] = pd.Categorical(summary["approach"], ORDER)
    return summary.sort_values(["run", "approach"]).reset_index(drop=True)


def comparison_figure(summary: pd.DataFrame, out: Path) -> None:
    """Plot each metric by approach, with one bar per run."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = {**METRIC_LABELS, "relative_mutation_score": "Relative mutation score"}
    metrics = [m for m in labels if m in summary and summary[m].notna().any()]
    runs = list(summary["run"].unique())
    approaches = [a for a in ORDER if a in set(summary.approach)]
    ncols = min(3, len(metrics))
    nrows = math.ceil(len(metrics) / ncols)
    fig, axes = plt.subplots(
        nrows, ncols, figsize=(3.6 * ncols, 3 * nrows), sharey=True, squeeze=False
    )
    width = 0.8 / len(runs)
    for ax, metric in zip(axes.flat, metrics, strict=False):
        for i, run in enumerate(runs):
            data = summary[summary["run"] == run].set_index("approach")
            xs = [j + (i - (len(runs) - 1) / 2) * width for j in range(len(approaches))]
            ax.bar(
                xs,
                data.reindex(approaches)[metric],
                width * 0.9,
                label=f"{run} ({data.model.iloc[0]})",
            )
        ax.set_title(labels[metric])
        ax.set_xticks(
            range(len(approaches)), [LABELS[a] for a in approaches], fontsize=8
        )
        ax.set_ylim(0, 1.05)
        ax.set_ylabel("Mean over suites")
        ax.yaxis.grid(True, alpha=0.25)
        ax.set_axisbelow(True)
    for ax in list(axes.flat)[len(metrics) :]:
        ax.set_visible(False)
    handles, legend_labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, legend_labels, loc="upper center", ncol=min(3, len(runs)))
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(out / "fig_comparison.png", dpi=300)
    plt.close(fig)


def sign_test(wins: int, losses: int) -> float:
    """Exact two-sided sign test p-value (ties dropped)."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2**n
    return min(1.0, 2 * p)


def paired(suites: pd.DataFrame) -> str:
    """One-shot vs iterative on the same (benchmark, rep)."""
    key = ["benchmark", "rep"]
    a = suites[suites.approach == "one_shot"].set_index(key)
    b = suites[suites.approach == "iterative"].set_index(key)
    joined = a.merge(b, left_index=True, right_index=True, suffixes=("_one", "_it"))
    lines = [
        f"Paired suites (benchmark x rep): {len(joined)}",
        "",
        "| metric | iterative better | tie | one-shot better | sign test p |",
        "|---|---|---|---|---|",
    ]
    for m in METRIC_COLUMNS:
        x = joined[f"{m}_one"].astype(float)
        y = joined[f"{m}_it"].astype(float)
        mask = x.notna() & y.notna()
        wins, losses = int((y[mask] > x[mask]).sum()), int((y[mask] < x[mask]).sum())
        ties = int(mask.sum()) - wins - losses
        lines.append(
            f"| {m} | {wins} | {ties} | {losses} | {sign_test(wins, losses):.3g} |"
        )
    return "\n".join(lines) + "\n"


def by_attempt(llm: pd.DataFrame, max_attempt: int) -> pd.DataFrame:
    """Metrics after k revisions; runs that stopped early carry their last attempt."""
    rows = []
    for (bench, rep), g in llm.groupby(["benchmark", "rep"]):
        g = g.sort_values("attempt")
        for k in range(max_attempt + 1):
            last = g[g.attempt <= k].iloc[-1]
            rows.append(
                {
                    "benchmark": bench,
                    "rep": rep,
                    "attempt": k,
                    **{m: last[m] for m in ATTEMPT_METRICS},
                }
            )
    return summarize(pd.DataFrame(rows), ["attempt"])


def figures(summary: pd.DataFrame, attempts: pd.DataFrame, out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#52514e",
            "axes.labelcolor": "#0b0b0b",
            "xtick.color": "#52514e",
            "ytick.color": "#52514e",
        }
    )
    approaches = [a for a in ORDER if a in set(summary.approach)]
    s = summary.set_index("approach")
    metrics = [m for m in METRIC_LABELS if m in s and s[m].notna().any()]

    fig, ax = plt.subplots(figsize=(6.5, 2.8))
    width = 0.8 / len(approaches)
    for i, a in enumerate(approaches):
        xs = [j + (i - (len(approaches) - 1) / 2) * width for j in range(len(metrics))]
        vals = [s.loc[a, m] for m in metrics]
        bars = ax.bar(xs, vals, width * 0.9, color=COLORS[a], label=LABELS[a])
        ax.bar_label(
            bars,
            labels=[f"{v:.2f}" for v in vals],
            fontsize=7,
            padding=2,
            color="#52514e",
        )
    ax.set_xticks(range(len(metrics)), [METRIC_LABELS[m] for m in metrics])
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Mean over suites")
    ax.yaxis.grid(True, color="#e4e3df", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(
        frameon=False,
        ncol=len(approaches),
        loc="upper center",
        bbox_to_anchor=(0.5, 1.18),
    )
    fig.tight_layout()
    fig.savefig(out / "fig_metrics.png", dpi=300)
    plt.close(fig)

    # Small multiples: one panel per metric, shared 0-1 axis, so equal values
    # never hide each other.
    metrics = [m for m in metrics if m in attempts]
    fig, axes = plt.subplots(1, len(metrics), figsize=(6.5, 2.0), sharey=True)
    for ax, m in zip(axes, metrics, strict=True):
        ax.plot(
            attempts.attempt,
            attempts[m],
            color=COLORS["iterative"],
            linewidth=2,
            marker="o",
            markersize=5,
        )
        for x, y in zip(attempts.attempt, attempts[m], strict=True):
            ax.annotate(
                f"{y:.2f}",
                (x, y),
                textcoords="offset points",
                xytext=(0, -12),
                ha="center",
                fontsize=6,
                color="#52514e",
            )
        ax.set_title(METRIC_LABELS[m], fontsize=8)
        ax.set_xticks(attempts.attempt)
        ax.set_ylim(0, 1.05)
        ax.margins(x=0.2)
        ax.yaxis.grid(True, color="#e4e3df", linewidth=0.6)
    axes[0].set_ylabel("Mean over LLM runs")
    fig.supxlabel("Revisions after the first generation", fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "fig_attempts.png", dpi=300)
    plt.close(fig)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("run_dir", type=Path, nargs="+")
    parser.add_argument(
        "--out",
        type=Path,
        help="output directory (multi-run default: results/comparison)",
    )
    parser.add_argument("--no-figures", action="store_true")
    args = parser.parse_args(argv)
    if len(args.run_dir) > 1:
        try:
            summary = comparison_summary(args.run_dir)
        except ValueError as exc:
            parser.error(str(exc))
        out = args.out or Path("results") / "comparison"
        out.mkdir(parents=True, exist_ok=True)
        summary.to_csv(out / "comparison.csv", index=False)
        (out / "comparison.md").write_text(
            summary.to_markdown(index=False, floatfmt=".3f") + "\n"
        )
        if not args.no_figures:
            comparison_figure(summary, out)
        print(summary.to_string(index=False))
        print(f"Wrote {out}")
        return 0

    run_dir = args.run_dir[0]
    out = args.out or run_dir / "analysis"
    out.mkdir(parents=True, exist_ok=True)

    suites, llm = load(run_dir)
    add_relative_mutation(suites, run_dir)
    summary = summarize(suites, ["approach"])
    if "relative_mutation_score" in suites:
        rel = suites.groupby("approach")["relative_mutation_score"].mean()
        summary["relative_mutation_score"] = summary.approach.map(rel)
    summary["approach"] = pd.Categorical(summary.approach, ORDER)
    summary = summary.sort_values("approach")
    summary.to_csv(out / "summary.csv", index=False)
    (out / "summary.md").write_text(
        summary.to_markdown(index=False, floatfmt=".3f") + "\n"
    )
    summarize(suites, ["approach", "rep"]).to_csv(
        out / "summary_by_rep.csv", index=False
    )
    summarize(suites, ["benchmark", "approach"]).to_csv(
        out / "per_benchmark.csv", index=False
    )
    (out / "paired.md").write_text(paired(suites))

    attempts = None
    if not llm.empty:
        attempts = by_attempt(llm, int(llm.attempt.max()))
        attempts.to_csv(out / "by_attempt.csv", index=False)
        llm_suites = suites[suites.approach.isin(["one_shot", "iterative"])]
        cost = llm_suites.groupby("approach").agg(
            suites=("benchmark", "size"),
            mean_llm_calls=("attempt", lambda s: (s + 1).mean()),
            mean_input_tokens=("cum_input_tokens", "mean"),
            mean_output_tokens=("cum_output_tokens", "mean"),
            mean_cost_usd=("cum_cost_usd", "mean"),
            mean_llm_seconds=("cum_llm_seconds", "mean"),
        )
        cost.to_csv(out / "cost.csv")

    if not args.no_figures and attempts is not None:
        figures(summary, attempts, out)
    print(summary.to_string(index=False))
    print()
    print((out / "paired.md").read_text())
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
