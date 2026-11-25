"""LLM provider interface.

The generator depends only on ``LLMClient``: one method that takes a system
prompt and a user prompt and returns text. Implementations:

    * ``ClaudeCLIClient`` calls the Claude Code CLI in print mode (``claude -p``)
      with every tool disabled, no settings files, no MCP servers, no session
      persistence, and an empty working directory, so the model only sees our
      prompts. It authenticates with the user's Claude subscription login
      (optionally a separate ``CLAUDE_CONFIG_DIR``).
    * ``CopilotSDKClient`` is an optional local provider using the official
      Copilot SDK in empty mode, with no tools or repository discovery.
    * ``FakeLLMClient`` returns scripted responses, for tests (no network).

Note: the CLI does not expose temperature or a seed, so sampling uses the
model's defaults. Repetitions estimate the resulting variance.
"""

import json
import os
import subprocess
import tempfile
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Protocol

from test_agent.config.settings import Settings


@dataclass(frozen=True)
class LLMResponse:
    """One completion and its cost data."""

    text: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float | None = 0.0
    duration_seconds: float = 0.0
    premium_requests: float | None = None
    nano_aiu: float | None = None


class LLMError(RuntimeError):
    """The provider failed to return a completion."""


class LLMClient(Protocol):
    """Anything that turns a (system, prompt) pair into text."""

    def complete(self, system: str, prompt: str) -> LLMResponse: ...


class ClaudeCLIClient:
    """Calls ``claude -p`` as a plain text completion (no tools)."""

    def __init__(
        self,
        settings: Settings,
        run_command: Callable[..., subprocess.CompletedProcess] = subprocess.run,
        retries: int = 2,
    ) -> None:
        self.settings = settings
        self._run = run_command
        self.retries = retries

    def command(self, system: str) -> list[str]:
        return [
            "claude",
            "-p",
            "--model",
            self.settings.llm_model,
            "--tools",
            "",
            "--system-prompt",
            system,
            "--setting-sources",
            "",
            "--strict-mcp-config",
            "--no-session-persistence",
            "--output-format",
            "json",
        ]

    def _env(self) -> dict[str, str]:
        env = dict(os.environ)
        # Never let a stray API key in the environment redirect billing.
        env.pop("ANTHROPIC_API_KEY", None)
        if self.settings.claude_config_dir:
            env["CLAUDE_CONFIG_DIR"] = os.path.expanduser(
                self.settings.claude_config_dir
            )
        return env

    def complete(self, system: str, prompt: str) -> LLMResponse:
        last_error = "no attempt made"
        for attempt in range(self.retries + 1):
            if attempt:
                time.sleep(10 * attempt)
            start = time.monotonic()
            with tempfile.TemporaryDirectory(prefix="ta-llm-") as cwd:
                try:
                    proc = self._run(
                        self.command(system),
                        input=prompt,
                        capture_output=True,
                        text=True,
                        cwd=cwd,
                        env=self._env(),
                        timeout=self.settings.llm_timeout_seconds,
                    )
                except subprocess.TimeoutExpired:
                    last_error = "timed out"
                    continue
            try:
                return parse_cli_output(proc.stdout, time.monotonic() - start)
            except LLMError as exc:
                last_error = f"{exc}; exit {proc.returncode}; {proc.stderr[-300:]}"
        raise LLMError(f"claude CLI failed after retries: {last_error}")


def parse_cli_output(stdout: str, duration: float) -> LLMResponse:
    """Parse ``claude -p --output-format json`` output."""
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise LLMError("CLI output is not JSON") from exc
    if data.get("is_error") or data.get("subtype") not in (None, "success"):
        raise LLMError(f"CLI reported an error: {str(data.get('result'))[:300]}")
    usage = data.get("usage", {})
    models = list(data.get("modelUsage", {}))
    input_tokens = (
        usage.get("input_tokens", 0)
        + usage.get("cache_read_input_tokens", 0)
        + usage.get("cache_creation_input_tokens", 0)
    )
    return LLMResponse(
        text=data.get("result") or "",
        model=",".join(models),
        input_tokens=input_tokens,
        output_tokens=usage.get("output_tokens", 0),
        cost_usd=float(data.get("total_cost_usd") or 0.0),
        duration_seconds=duration,
    )


class FakeLLMClient:
    """Returns scripted responses in order and records every prompt."""

    def __init__(self, responses: Iterable[str], model: str = "fake") -> None:
        self._responses = list(responses)
        self.model = model
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, prompt: str) -> LLMResponse:
        self.calls.append((system, prompt))
        if not self._responses:
            raise LLMError("FakeLLMClient ran out of responses")
        return LLMResponse(self._responses.pop(0), self.model)


def make_client(settings: Settings) -> LLMClient:
    """Build the client named by ``settings.llm_provider``."""
    if settings.llm_provider == "claude-cli":
        return ClaudeCLIClient(settings)
    if settings.llm_provider == "copilot-sdk":
        try:
            from test_agent.agent.copilot import CopilotSDKClient
        except ModuleNotFoundError as exc:
            if exc.name != "copilot":
                raise
            raise LLMError(
                'Install the optional provider: python -m pip install -e ".[copilot]"'
            ) from exc
        return CopilotSDKClient(settings)
    raise ValueError(f"unknown LLM provider: {settings.llm_provider!r}")
