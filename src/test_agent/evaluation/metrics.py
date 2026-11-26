"""Metrics: test validity, coverage, and bug detection for one suite.

Pure functions over sandbox results. This module never calls the LLM or runs
tests. Every approach is measured with the same ``compute_metrics``.

Definitions:
    * valid test: collected by pytest and passes on the correct version.
    * validity: valid tests / collected tests (0 if nothing was collected).
    * coverage: line and branch coverage of the correct version by the
      valid tests only (0 if there are none). ``None`` when there are valid
      tests but the sandbox returned no coverage data, so the suite is
      unmeasured for coverage rather than counted as 0%.
    * detected: at least one valid test does not pass on the buggy version
      (fails, errors, times out, or crashes). ``None`` if the buggy run hit an
      infrastructure error, so it is neither a detection nor a miss.
    * mutation score: killed mutants / measured mutants, where a mutant is
      killed if at least one valid test does not pass on it (see
      ``test_agent.mutation``). ``None`` when mutants were not run.
"""

from collections import Counter
from dataclasses import asdict, dataclass

import pandas as pd

from test_agent.execution.suite_run import SuiteRun


@dataclass(frozen=True)
class SuiteMetrics:
    """The measurements for one test suite on one benchmark."""

    total_tests: int
    valid_tests: int
    validity: float
    collection_error: bool
    line_coverage: float | None
    branch_coverage: float | None
    detected: bool | None
    tests_failing_on_buggy: int
    outcome_counts: dict[str, int]
    mutants_total: int | None = None
    mutants_killed: int | None = None
    mutation_score: float | None = None
    killed_mutants: list[str] | None = None
    measured_mutants: list[str] | None = None

    def to_record(self) -> dict:
        record = asdict(self)
        counts = record.pop("outcome_counts")
        record.update({f"n_{k}": v for k, v in counts.items()})
        return record


def compute_metrics(
    run: SuiteRun, mutation_kills: dict[str, bool | None] | None = None
) -> SuiteMetrics:
    """Compute every metric from one suite's sandbox (and mutant) results."""
    correct = run.correct
    total = len(correct.outcomes)
    valid = run.valid_ids
    cov = run.coverage

    detected: bool | None
    failing = 0
    if not valid:
        detected = False
    elif run.buggy is None or (run.buggy.sandbox_error and not run.buggy.timed_out):
        detected = None
    else:
        on_buggy = {o.nodeid: o.outcome for o in run.buggy.outcomes}
        failing = sum(1 for nodeid in valid if on_buggy.get(nodeid) != "passed")
        detected = failing > 0

    line: float | None
    branch: float | None
    if not valid:
        line = branch = 0.0
    elif cov is None:
        line = branch = None  # coverage was not measured
    else:
        line, branch = cov.line_rate, cov.branch_rate

    return SuiteMetrics(
        total_tests=total,
        valid_tests=len(valid),
        validity=len(valid) / total if total else 0.0,
        collection_error=bool(correct.collection_errors) or total == 0,
        line_coverage=line,
        branch_coverage=branch,
        detected=detected,
        tests_failing_on_buggy=failing,
        outcome_counts=dict(Counter(o.outcome for o in correct.outcomes)),
        **_mutation_fields(mutation_kills),
    )


def _mutation_fields(kills: dict[str, bool | None] | None) -> dict:
    if kills is None:
        return {}
    measured = {m: k for m, k in kills.items() if k is not None}
    killed = sorted(m for m, k in measured.items() if k)
    return {
        "mutants_total": len(measured),
        "mutants_killed": len(killed),
        "mutation_score": len(killed) / len(measured) if measured else None,
        "killed_mutants": killed,
        "measured_mutants": sorted(measured),
    }


def relative_mutation_scores(
    df: pd.DataFrame, generated: dict[str, list[str]] | None = None
) -> pd.Series:
    """Mutation score relative to the mutants that ANY suite kills.

    Per benchmark, the pool is the union of mutants killed by any suite in
    ``df``. Each suite is scored only on the pool mutants it actually
    measured (infrastructure failures are neither kills nor survivals).
    Records without ``measured_mutants`` (older runs) count as having
    measured every generated mutant only if ``mutants_total`` matches
    ``generated``; otherwise their score is NaN.
    """
    pools: dict[str, set[str]] = {}
    for bench, group in df.groupby("benchmark"):
        pools[bench] = set().union(
            *(set(k) for k in group["killed_mutants"] if isinstance(k, list))
        )

    def score(row) -> float:
        killed = row.get("killed_mutants")
        if not isinstance(killed, list):
            return float("nan")
        measured = row.get("measured_mutants")
        if not isinstance(measured, list):
            ids = (generated or {}).get(row["benchmark"])
            if ids is None or row.get("mutants_total") != len(ids):
                return float("nan")
            measured = ids
        pool = pools[row["benchmark"]] & set(measured)
        if not pool:
            return float("nan")
        return len(set(killed) & pool) / len(pool)

    return df.apply(score, axis=1)


METRIC_COLUMNS = [
    "validity",
    "line_coverage",
    "branch_coverage",
    "detected",
    "mutation_score",
]


def summarize(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Mean of each metric per group (``detected`` becomes the detection rate).

    Rows whose ``detected`` is missing (infrastructure errors) are excluded
    from the detection rate only, and counted in ``n_unmeasured``. Rows whose
    coverage is missing are excluded from the coverage means only, and counted
    in ``n_coverage_unmeasured``.
    """
    data = df.copy()
    data["detected"] = data["detected"].astype("float")
    columns = [c for c in METRIC_COLUMNS if c in data]
    data[columns] = data[columns].astype("float")
    grouped = data.groupby(by)
    out = grouped[columns].mean()
    out["n_suites"] = grouped.size()
    out["n_unmeasured"] = grouped["detected"].apply(lambda s: int(s.isna().sum()))
    if "line_coverage" in data:
        out["n_coverage_unmeasured"] = grouped["line_coverage"].apply(
            lambda s: int(s.isna().sum())
        )
    return out.rename(columns={"detected": "detection_rate"}).reset_index()
