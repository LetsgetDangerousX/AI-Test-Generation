"""Tests for prompts, code extraction, validation, and the LLM clients."""

import json
import subprocess
import sys

import pytest

from test_agent.agent.llm import (
    ClaudeCLIClient,
    FakeLLMClient,
    LLMError,
    make_client,
    parse_cli_output,
)
from test_agent.agent.prompts import generation_prompt, revision_prompt
from test_agent.agent.test_generator import extract_code, generate
from test_agent.agent.validator import validate_test_source
from test_agent.analyzer.code_analyzer import analyze_source
from test_agent.config.settings import Settings

INFO = analyze_source(
    "def gcd(a, b):\n    return a if b == 0 else gcd(b, a % b)\n", "gcd"
)


def test_optional_sdk_is_not_required_for_claude(monkeypatch):
    monkeypatch.setitem(sys.modules, "copilot", None)
    monkeypatch.delitem(sys.modules, "test_agent.agent.copilot", raising=False)
    assert isinstance(make_client(Settings()), ClaudeCLIClient)
    with pytest.raises(LLMError, match="pip install"):
        make_client(Settings(llm_provider="copilot-sdk"))


# --- code extraction -------------------------------------------------------


def test_extract_code_takes_longest_python_block():
    text = (
        "Here:\n```python\nx = 1\n```\nand\n"
        "```python\nimport pytest\ndef test_a():\n    pass\n```"
    )
    assert extract_code(text) == "import pytest\ndef test_a():\n    pass\n"


def test_extract_code_without_fence_returns_text():
    assert extract_code("def test_a():\n    pass") == "def test_a():\n    pass\n"


def test_generate_uses_llm_and_extracts():
    llm = FakeLLMClient(
        [
            "```python\nfrom gcd import gcd\n"
            "def test_x():\n    assert gcd(4, 2) == 2\n```"
        ]
    )
    gen = generate(llm, "PROMPT")
    assert "def test_x" in gen.test_source
    assert llm.calls[0][1] == "PROMPT"


# --- prompts ---------------------------------------------------------------


def test_generation_prompt_contains_code_spec_and_analysis():
    prompt = generation_prompt(INFO, "Greatest common divisor", {}, 3)
    assert "from gcd import gcd" in prompt
    assert "Greatest common divisor" in prompt
    assert "   1 | def gcd(a, b):" in prompt
    assert "recursive" in prompt


def test_prompt_shows_support_modules():
    prompt = generation_prompt(INFO, None, {"node.py": "class Node: pass"}, 3)
    assert "from node import" in prompt and "class Node: pass" in prompt


def test_revision_prompt_includes_previous_tests_and_feedback():
    prompt = revision_prompt(INFO, None, {}, 3, "def test_old(): pass", "2 of 3 passed")
    assert "def test_old(): pass" in prompt
    assert "2 of 3 passed" in prompt
    assert prompt.startswith(generation_prompt(INFO, None, {}, 3))


# --- validator -------------------------------------------------------------


def test_validator_accepts_good_file():
    src = (
        "import pytest, math\nfrom gcd import gcd\n"
        "class TestG:\n    def test_a(self):\n        assert gcd(2, 2) == 2\n"
    )
    result = validate_test_source(src, "gcd")
    assert result.ok and result.test_names == ["TestG.test_a"]


@pytest.mark.parametrize(
    ("src", "fragment"),
    [
        ("def test_a(:\n", "SyntaxError"),
        ("from gcd import gcd\nx = 1\n", "no test functions"),
        ("def test_a():\n    pass\n", "never imported"),
        (
            "from gcd import gcd\nimport hypothesis\ndef test_a():\n    pass\n",
            "`hypothesis`",
        ),
        (
            "from gcd import gcd\nfrom helpers import h\ndef test_a():\n    pass\n",
            "`helpers`",
        ),
    ],
)
def test_validator_rejects(src, fragment):
    result = validate_test_source(src, "gcd")
    assert not result.ok
    assert any(fragment in e for e in result.errors)


def test_validator_allows_local_support_modules():
    src = "from gcd import gcd\nfrom node import Node\ndef test_a():\n    pass\n"
    assert validate_test_source(src, "gcd", {"node"}).ok


# --- Claude CLI client -----------------------------------------------------

CLI_OK = json.dumps(
    {
        "type": "result",
        "subtype": "success",
        "is_error": False,
        "result": "```python\ndef test_a(): pass\n```",
        "total_cost_usd": 0.01,
        "usage": {
            "input_tokens": 5,
            "cache_read_input_tokens": 100,
            "cache_creation_input_tokens": 10,
            "output_tokens": 50,
        },
        "modelUsage": {"claude-sonnet-5-5": {}},
    }
)


def test_parse_cli_output():
    resp = parse_cli_output(CLI_OK, 1.5)
    assert resp.text.startswith("```python")
    assert (resp.input_tokens, resp.output_tokens) == (115, 50)
    assert resp.model == "claude-sonnet-5-5" and resp.cost_usd == 0.01


@pytest.mark.parametrize(
    "stdout", ["not json", json.dumps({"is_error": True, "result": "x"})]
)
def test_parse_cli_output_errors(stdout):
    with pytest.raises(LLMError):
        parse_cli_output(stdout, 0)


def test_cli_command_disables_tools_and_settings(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "should-not-leak")
    seen = {}

    def fake_run(cmd, **kw):
        seen.update(cmd=cmd, **kw)
        return subprocess.CompletedProcess(cmd, 0, CLI_OK, "")

    client = ClaudeCLIClient(Settings(claude_config_dir="/x/cfg"), run_command=fake_run)
    client.complete("SYS", "PROMPT")
    cmd = seen["cmd"]
    assert cmd[cmd.index("--tools") + 1] == ""
    assert cmd[cmd.index("--setting-sources") + 1] == ""
    assert "--strict-mcp-config" in cmd and "--no-session-persistence" in cmd
    assert cmd[cmd.index("--system-prompt") + 1] == "SYS"
    assert seen["input"] == "PROMPT"
    assert "ANTHROPIC_API_KEY" not in seen["env"]
    assert seen["env"]["CLAUDE_CONFIG_DIR"] == "/x/cfg"


def test_cli_client_retries_then_fails(monkeypatch):
    monkeypatch.setattr("test_agent.agent.llm.time.sleep", lambda s: None)
    calls = []

    def fake_run(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 1, "", "rate limited")

    with pytest.raises(LLMError, match="rate limited"):
        ClaudeCLIClient(Settings(), run_command=fake_run, retries=2).complete("s", "p")
    assert len(calls) == 3


def test_fake_client_runs_out():
    with pytest.raises(LLMError):
        FakeLLMClient([]).complete("s", "p")


# Synthetic events follow the Copilot CLI 1.0.114 JSONL schema.
