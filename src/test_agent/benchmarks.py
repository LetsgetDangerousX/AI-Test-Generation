"""Benchmark suite: the QuixBugs programs imported into ``benchmarks/``.

Each benchmark has a correct version, a buggy version with one defect, the
QuixBugs specification text, and the QuixBugs tests (the manual baseline).
See ``scripts/import_quixbugs.py`` for how the files were produced.
"""

import json
from dataclasses import dataclass
from pathlib import Path

from test_agent.execution.test_runner import Workspace

DEFAULT_ROOT = Path(__file__).resolve().parents[2] / "benchmarks"


@dataclass(frozen=True)
class Benchmark:
    """One program under test."""

    name: str
    correct_source: str
    buggy_source: str
    spec: str | None
    support_files: dict[str, str]
    manual_test_files: dict[str, str]

    def workspace(
        self, test_files: dict[str, str], *, buggy: bool = False
    ) -> Workspace:
        """A sandbox workspace running ``test_files`` on one version."""
        return Workspace(
            module_name=self.name,
            module_source=self.buggy_source if buggy else self.correct_source,
            test_files=test_files,
            support_files=self.support_files,
        )


def load_benchmarks(
    root: Path = DEFAULT_ROOT, names: list[str] | None = None
) -> list[Benchmark]:
    """Load benchmarks from ``root/manifest.json`` (all, or only ``names``)."""
    manifest = json.loads((root / "manifest.json").read_text())
    programs = manifest["programs"]
    if names is not None:
        known = {p["name"] for p in programs}
        unknown = sorted(set(names) - known)
        if unknown:
            raise ValueError(f"unknown benchmarks: {', '.join(unknown)}")
        programs = [p for p in programs if p["name"] in names]
    node = (root / "support" / "node.py").read_text()
    return [
        Benchmark(
            name=p["name"],
            correct_source=(root / "correct" / f"{p['name']}.py").read_text(),
            buggy_source=(root / "buggy" / f"{p['name']}.py").read_text(),
            spec=p["spec"],
            support_files={"node.py": node} if p["needs_node"] else {},
            manual_test_files={
                f: (root / "manual_tests" / f).read_text()
                for f in p["manual_test_files"]
            },
        )
        for p in programs
    ]


def source_commit(root: Path = DEFAULT_ROOT) -> str:
    """The QuixBugs commit the benchmarks were imported from."""
    return json.loads((root / "manifest.json").read_text())["commit"]
