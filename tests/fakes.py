"""Test doubles shared by the unit tests (no Docker, no network, no LLM)."""

from collections.abc import Callable

from test_agent.execution.test_runner import Coverage, RunResult, TestOutcome, Workspace

FULL = Coverage(10, 10, 4, 4)


def outcomes(**by_id: str) -> list[TestOutcome]:
    """outcomes(t1="passed", t2="failed") -> [TestOutcome, ...]"""
    return [
        TestOutcome(f"test_generated.py::{k}", v, "" if v == "passed" else "boom")
        for k, v in by_id.items()
    ]


def result(
    outs: list[TestOutcome], coverage: Coverage | None = None, **kw
) -> RunResult:
    return RunResult(
        outs, kw.pop("collection_errors", []), coverage, 0, False, 0.1, **kw
    )


class FakeRunner:
    """Answers ``run`` with ``decide(workspace)``; records every call."""

    def __init__(
        self,
        decide: Callable[[Workspace], list[TestOutcome]],
        coverage: Coverage | None = FULL,
    ) -> None:
        self.decide = decide
        self.coverage = coverage
        self.calls: list[tuple[Workspace, list[str] | None, bool]] = []

    def run(self, workspace, *, select=None, coverage=False, exitfirst=False):
        self.calls.append((workspace, select, coverage))
        outs = self.decide(workspace)
        if select is not None:
            outs = [o for o in outs if o.nodeid in select]
        return result(outs, self.coverage if coverage else None)
