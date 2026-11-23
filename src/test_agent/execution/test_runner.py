"""Test runner: executes pytest suites inside a disposable Docker container.

Generated tests are untrusted code produced by an LLM. This module never
imports or executes them on the host. It writes the module under test and the
test files to a temporary workspace, then runs them in the sandbox image
(``docker/sandbox``) with:

    * no network (``--network none``);
    * a read-only root filesystem and a read-only workspace mount, with a
      size-limited tmpfs as the only writable location;
    * memory, CPU, process-count, open-file and file-size limits;
    * all Linux capabilities dropped, no privilege escalation, a non-root user;
    * a per-test timeout (pytest-timeout) and a whole-run timeout, enforced
      inside the container and again on the host with ``docker kill``;
    * no host environment variables, credentials, or home directory: Docker
      passes none unless asked, and only the workspace is mounted.

The container prints one JSON object (see ``docker/sandbox/driver.py``), which
is parsed into a ``RunResult``.
"""

import json
import os
import subprocess
import tempfile
import time
import uuid
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath, PureWindowsPath

from test_agent.config.settings import Settings

# Final outcome of one test, aggregated over its setup/call/teardown phases.
PASSED, FAILED, ERROR, TIMEOUT, SKIPPED, CRASHED = (
    "passed",
    "failed",
    "error",
    "timeout",
    "skipped",
    "crashed",
)


@dataclass(frozen=True)
class Workspace:
    """Everything one sandbox run needs: the module and the test files."""

    module_name: str
    module_source: str
    test_files: dict[str, str]
    support_files: dict[str, str] = field(default_factory=dict)

    def pytest_targets(self) -> list[str]:
        """Test files to pass to pytest (``test_*.py``); helpers are not."""
        return sorted(
            path
            for path in self.test_files
            if PurePosixPath(path).name.startswith("test_") and path.endswith(".py")
        )


@dataclass(frozen=True)
class TestOutcome:
    """Final outcome of one collected test."""

    __test__ = False  # not a pytest test class

    nodeid: str
    outcome: str
    message: str = ""


@dataclass(frozen=True)
class Coverage:
    """Statement and branch coverage of the module under test."""

    num_statements: int
    covered_lines: int
    num_branches: int
    covered_branches: int
    missing_lines: list[int] = field(default_factory=list)
    missing_branches: list[list[int]] = field(default_factory=list)

    @property
    def line_rate(self) -> float:
        return self.covered_lines / self.num_statements if self.num_statements else 1.0

    @property
    def branch_rate(self) -> float:
        return self.covered_branches / self.num_branches if self.num_branches else 1.0


@dataclass(frozen=True)
class RunResult:
    """Structured result of one sandbox run."""

    outcomes: list[TestOutcome]
    collection_errors: list[str]
    coverage: Coverage | None
    exit_code: int | None
    timed_out: bool
    duration_seconds: float
    sandbox_error: str | None = None
    log_tail: str = ""

    @property
    def passed_ids(self) -> list[str]:
        return [o.nodeid for o in self.outcomes if o.outcome == PASSED]

    @property
    def not_passed(self) -> list[TestOutcome]:
        return [o for o in self.outcomes if o.outcome != PASSED]


def _final_outcome(reports: list[dict]) -> tuple[str, str]:
    """Combine one test's phase reports into a single outcome and message."""
    if not reports:
        return CRASHED, "collected but never reported (process killed?)"
    for r in reports:
        if r["outcome"] == "failed":
            msg = r.get("message", "")
            if r["when"] != "call":
                return ERROR, msg
            return (TIMEOUT if "Timeout >" in msg else FAILED), msg
    if any(r["outcome"] == "skipped" for r in reports):
        return SKIPPED, ""
    whens = {r["when"] for r in reports}
    if "call" in whens and "teardown" in whens:
        return PASSED, ""
    return CRASHED, "test started but did not finish (process killed?)"


def aggregate_records(records: list[dict]) -> tuple[list[TestOutcome], list[str]]:
    """Turn the sandbox plugin's JSON lines into outcomes and collection errors."""
    collected: list[str] = []
    phases: dict[str, list[dict]] = defaultdict(list)
    errors: list[str] = []
    for r in records:
        kind = r.get("kind")
        if kind == "collected":
            collected.extend(r["nodeids"])
        elif kind == "collect_error":
            errors.append(f"{r['nodeid']}: {r['message']}")
        elif kind == "test":
            phases[r["nodeid"]].append(r)
    order = collected + [n for n in phases if n not in collected]
    outcomes = [TestOutcome(n, *_final_outcome(phases.get(n, []))) for n in order]
    return outcomes, errors


def parse_driver_output(stdout: str, duration: float) -> RunResult:
    """Parse the driver's JSON (the last stdout line) into a ``RunResult``."""
    lines = [line for line in stdout.strip().splitlines() if line.strip()]
    try:
        data = json.loads(lines[-1])
    except (IndexError, json.JSONDecodeError):
        return RunResult(
            [], [], None, None, False, duration, "unreadable sandbox output"
        )
    outcomes, errors = aggregate_records(data.get("records", []))
    cov = data.get("coverage")
    return RunResult(
        outcomes=outcomes,
        collection_errors=errors,
        coverage=Coverage(**cov) if cov else None,
        exit_code=data.get("exit_code"),
        timed_out=bool(data.get("timed_out")),
        duration_seconds=duration,
        log_tail=data.get("log_tail", ""),
    )


def docker_command(settings: Settings, workdir: Path, name: str) -> list[str]:
    """The ``docker run`` command with every isolation flag."""
    return [
        "docker",
        "run",
        "--rm",
        "--name",
        name,
        "--network",
        "none",
        "--read-only",
        "--tmpfs",
        "/tmp:rw,size=64m,mode=1777",
        "--memory",
        settings.sandbox_memory,
        "--memory-swap",
        settings.sandbox_memory,
        "--cpus",
        str(settings.sandbox_cpus),
        "--pids-limit",
        str(settings.sandbox_pids),
        "--ulimit",
        "nofile=256:256",
        "--ulimit",
        "fsize=33554432:33554432",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--user",
        "65534:65534",
        "-v",
        f"{workdir}:/work:ro",
        settings.sandbox_image,
    ]


def _safe_relative(path: str) -> PurePosixPath:
    """A workspace-relative POSIX path; rejects anything that could escape.

    Checked under both POSIX and Windows rules, so ``..\\x``, ``C:\\x`` and
    ``\\x`` are rejected on every platform.
    """
    posix, win = PurePosixPath(path), PureWindowsPath(path)
    if (
        not path
        or "\\" in path
        or posix.is_absolute()
        or win.is_absolute()
        or win.drive
        or win.root
        or ".." in posix.parts
        or ".." in win.parts
    ):
        raise ValueError(f"unsafe workspace path: {path!r}")
    return posix


def write_workspace(
    workspace: Workspace,
    directory: Path,
    *,
    select: list[str] | None,
    coverage: bool,
    settings: Settings,
    exitfirst: bool = False,
) -> None:
    """Write the module, tests, and the driver's config.json to ``directory``."""
    files = {f"{workspace.module_name}.py": workspace.module_source}
    files.update(workspace.support_files)
    files.update(workspace.test_files)
    root = directory.resolve()
    for rel, content in files.items():
        target = directory / _safe_relative(rel)
        if not target.resolve().is_relative_to(root):
            raise ValueError(f"workspace path escapes the workspace: {rel!r}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    config = {
        "module": workspace.module_name,
        "test_files": workspace.pytest_targets(),
        "select": select,
        "coverage": coverage,
        "exitfirst": exitfirst,
        "per_test_timeout": settings.per_test_timeout_seconds,
        "overall_timeout": settings.execution_timeout_seconds,
    }
    (directory / "config.json").write_text(json.dumps(config))
    # The container runs as an unprivileged user and must be able to read.
    for root, _dirs, names in os.walk(directory):
        os.chmod(root, 0o755)
        for n in names:
            os.chmod(os.path.join(root, n), 0o644)


class SandboxRunner:
    """Runs a ``Workspace`` in the sandbox container and returns a ``RunResult``."""

    def __init__(
        self,
        settings: Settings,
        run_command: Callable[..., subprocess.CompletedProcess] = subprocess.run,
    ) -> None:
        self.settings = settings
        self._run = run_command

    def run(
        self,
        workspace: Workspace,
        *,
        select: list[str] | None = None,
        coverage: bool = False,
        exitfirst: bool = False,
    ) -> RunResult:
        """Run the workspace's tests (only ``select`` node IDs, if given).

        ``exitfirst`` stops at the first failing test (enough to decide whether
        a mutant is killed); tests after it are reported as ``crashed``.
        """
        if select is not None and not select:
            return RunResult([], [], None, None, False, 0.0, "nothing selected")
        name = f"ta-sbx-{uuid.uuid4().hex[:12]}"
        start = time.monotonic()
        with tempfile.TemporaryDirectory(prefix="ta-ws-") as tmp:
            workdir = Path(tmp)
            write_workspace(
                workspace,
                workdir,
                select=select,
                coverage=coverage,
                settings=self.settings,
                exitfirst=exitfirst,
            )
            cmd = docker_command(self.settings, workdir, name)
            try:
                proc = self._run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=self.settings.execution_timeout_seconds + 60,
                    env={"PATH": os.environ.get("PATH", "")},
                )
            except subprocess.TimeoutExpired:
                self._run(["docker", "kill", name], capture_output=True)
                return RunResult(
                    [], [], None, None, True, time.monotonic() - start, "host timeout"
                )
        duration = time.monotonic() - start
        result = parse_driver_output(proc.stdout, duration)
        if result.sandbox_error and proc.returncode != 0:
            return RunResult(
                [],
                [],
                None,
                proc.returncode,
                False,
                duration,
                f"docker exited {proc.returncode}: {proc.stderr[-500:]}",
            )
        return result

    def image_id(self) -> str | None:
        """The sandbox image ID, recorded with results for reproducibility."""
        proc = self._run(
            [
                "docker",
                "image",
                "inspect",
                "--format",
                "{{.Id}}",
                self.settings.sandbox_image,
            ],
            capture_output=True,
            text=True,
        )
        return proc.stdout.strip() or None if proc.returncode == 0 else None
