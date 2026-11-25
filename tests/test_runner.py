"""Tests for the sandbox runner (pure parts) plus one Docker integration test."""

import json
import shutil
import subprocess

import pytest

from test_agent.config.settings import Settings
from test_agent.execution.test_runner import (
    SandboxRunner,
    Workspace,
    aggregate_records,
    docker_command,
    parse_driver_output,
    write_workspace,
)

WS = Workspace(
    "gcd",
    "def gcd(a, b):\n    return a if b == 0 else gcd(b, a % b)\n",
    {
        "test_generated.py": "from gcd import gcd\n\n"
        "def test_ok():\n    assert gcd(4, 6) == 2\n\n"
        "def test_bad():\n    assert gcd(4, 6) == 3\n",
        "helpers/data.json": "{}",
    },
)


def rec(nodeid, when, outcome, message=""):
    return {
        "kind": "test",
        "nodeid": nodeid,
        "when": when,
        "outcome": outcome,
        "message": message,
    }


def test_aggregate_records_combines_phases():
    records = [
        {"kind": "collected", "nodeids": ["a", "b", "c", "d", "e", "f"]},
        rec("a", "setup", "passed"),
        rec("a", "call", "passed"),
        rec("a", "teardown", "passed"),
        rec("b", "setup", "passed"),
        rec("b", "call", "failed", "assert 1 == 2"),
        rec("c", "setup", "failed", "fixture missing"),
        rec("d", "setup", "passed"),
        rec("d", "call", "failed", "Failed: Timeout >3.0s"),
        rec("e", "setup", "skipped"),
        # f: collected, never reported (killed)
        {"kind": "collect_error", "nodeid": "x.py", "message": "SyntaxError"},
    ]
    outs, errors = aggregate_records(records)
    assert [(o.nodeid, o.outcome) for o in outs] == [
        ("a", "passed"),
        ("b", "failed"),
        ("c", "error"),
        ("d", "timeout"),
        ("e", "skipped"),
        ("f", "crashed"),
    ]
    assert outs[1].message == "assert 1 == 2"
    assert errors == ["x.py: SyntaxError"]


def test_parse_driver_output_reads_last_line():
    payload = {
        "exit_code": 1,
        "timed_out": False,
        "log_tail": "",
        "records": [
            {"kind": "collected", "nodeids": ["t"]},
            rec("t", "call", "passed"),
            rec("t", "teardown", "passed"),
        ],
        "coverage": {
            "num_statements": 4,
            "covered_lines": 3,
            "num_branches": 2,
            "covered_branches": 1,
            "missing_lines": [4],
            "missing_branches": [[2, 4]],
        },
    }
    result = parse_driver_output("noise\n" + json.dumps(payload) + "\n", 1.0)
    assert result.passed_ids == ["t"]
    assert result.coverage.line_rate == 0.75 and result.coverage.branch_rate == 0.5


def test_parse_driver_output_garbage():
    assert parse_driver_output("", 0).sandbox_error == "unreadable sandbox output"


def test_docker_command_has_isolation_flags(tmp_path):
    workdir = tmp_path / "workspace with spaces"
    cmd = docker_command(Settings(), workdir, "n")
    joined = " ".join(cmd)
    for flag in [
        "--network none",
        "--read-only",
        "--cap-drop ALL",
        "--security-opt no-new-privileges",
        "--user 65534:65534",
        "--memory 512m",
        "--pids-limit 64",
    ]:
        assert flag in joined
    assert cmd[cmd.index("-v") + 1] == f"{workdir}:/work:ro"
    assert not any(c.startswith("-e") or c == "--env" for c in cmd)


def test_write_workspace(tmp_path):
    write_workspace(WS, tmp_path, select=["x"], coverage=True, settings=Settings())
    config = json.loads((tmp_path / "config.json").read_text())
    assert config["test_files"] == ["test_generated.py"]
    assert config["select"] == ["x"] and config["coverage"] is True
    assert (tmp_path / "gcd.py").exists() and (
        tmp_path / "helpers" / "data.json"
    ).exists()


@pytest.mark.parametrize(
    "bad",
    [
        "../escape.py",
        "/etc/passwd",
        "..\\escape.py",
        "C:\\escape.py",
        "\\escape.py",
        "C:escape.py",
        "",
    ],
)
def test_write_workspace_rejects_unsafe_paths(tmp_path, bad):
    ws = Workspace("m", "", {bad: "x"})
    with pytest.raises(ValueError):
        write_workspace(ws, tmp_path, select=None, coverage=False, settings=Settings())


def test_runner_empty_selection_skips_docker():
    def never(*a, **k):
        raise AssertionError("docker must not run")

    assert (
        SandboxRunner(Settings(), run_command=never).run(WS, select=[]).outcomes == []
    )


def test_runner_host_timeout_kills_container():
    calls = []

    def fake(cmd, **kw):
        calls.append(cmd)
        if cmd[:2] == ["docker", "run"]:
            raise subprocess.TimeoutExpired(cmd, 1)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    result = SandboxRunner(Settings(), run_command=fake).run(WS)
    assert result.timed_out and result.sandbox_error == "host timeout"
    assert calls[1][:2] == ["docker", "kill"]


def _docker_ready() -> bool:
    if not shutil.which("docker"):
        return False
    image = Settings().sandbox_image
    return (
        subprocess.run(
            ["docker", "image", "inspect", image], capture_output=True
        ).returncode
        == 0
    )


@pytest.mark.docker
@pytest.mark.skipif(
    not _docker_ready(), reason="Docker or the sandbox image is not available"
)
def test_sandbox_end_to_end():
    runner = SandboxRunner(Settings())
    result = runner.run(WS)
    assert {o.nodeid.split("::")[1]: o.outcome for o in result.outcomes} == {
        "test_ok": "passed",
        "test_bad": "failed",
    }
    cov = runner.run(WS, select=result.passed_ids, coverage=True).coverage
    assert cov.line_rate == 1.0

    # The sandbox has no network and no host environment.
    probe = Workspace(
        "m",
        "",
        {
            "test_probe.py": (
                "import os, socket, pytest\n"
                "def test_no_network():\n"
                "    with pytest.raises(OSError):\n"
                "        socket.create_connection(('1.1.1.1', 53), timeout=2)\n"
                "def test_no_host_env():\n"
                "    assert 'ANTHROPIC_API_KEY' not in os.environ\n"
                "    assert os.environ['HOME'] == '/tmp'\n"
                "def test_read_only_workspace():\n"
                "    with pytest.raises(OSError):\n"
                "        open('/work/x', 'w')\n"
                "def test_hang_times_out():\n"
                "    while True:\n"
                "        pass\n"
            )
        },
    )
    outs = {o.nodeid.split("::")[1]: o.outcome for o in runner.run(probe).outcomes}
    assert outs == {
        "test_no_network": "passed",
        "test_no_host_env": "passed",
        "test_read_only_workspace": "passed",
        "test_hang_times_out": "timeout",
    }


def test_passed_call_without_teardown_is_crashed():
    records = [
        {"kind": "collected", "nodeids": ["t"]},
        rec("t", "setup", "passed"),
        rec("t", "call", "passed"),
        # process died during teardown: no teardown report
    ]
    outs, _ = aggregate_records(records)
    assert outs[0].outcome == "crashed"


def test_write_workspace_rejects_symlink_escape(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    ws_dir = tmp_path / "ws"
    ws_dir.mkdir()
    (ws_dir / "link").symlink_to(outside)
    ws = Workspace("m", "", {"link/x.py": "x"})
    with pytest.raises(ValueError, match="escapes"):
        write_workspace(ws, ws_dir, select=None, coverage=False, settings=Settings())
