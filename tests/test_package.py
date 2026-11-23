"""Tests for the top-level package and the CLI, with fakes."""

import pytest

import test_agent
from test_agent.agent.llm import FakeLLMClient
from test_agent.main import generate_command, main

from .fakes import FULL, FakeRunner, outcomes


def test_package_has_version():
    assert isinstance(test_agent.__version__, str)


def test_cli_requires_a_command():
    with pytest.raises(SystemExit):
        main([])


def test_generate_command_writes_final_tests(tmp_path, capsys):
    src = tmp_path / "f.py"
    src.write_text("def f(x):\n    return x\n")
    out = tmp_path / "test_out.py"
    args = type(
        "A", (), {"file": str(src), "out": str(out), "max_revisions": 2, "support": []}
    )
    llm = FakeLLMClient(
        ["```python\nfrom f import f\ndef test_a():\n    assert f(1) == 1\n```"]
    )
    runner = FakeRunner(lambda ws: outcomes(a="passed"), coverage=FULL)
    assert generate_command(args, llm=llm, runner=runner) == 0
    assert "def test_a" in out.read_text()
    assert "stopped: complete" in capsys.readouterr().out
