"""Offline tests for the optional SDK provider; install the copilot extra."""

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

pytest.importorskip("copilot", reason="optional copilot extra is not installed")

from copilot.session_events import AssistantMessageData  # noqa: E402

from test_agent.agent import copilot as provider  # noqa: E402
from test_agent.agent.llm import ClaudeCLIClient, LLMError, make_client  # noqa: E402
from test_agent.config.settings import Settings  # noqa: E402


@pytest.fixture
def sdk(monkeypatch):
    state = SimpleNamespace(client_closed=False, session_closed=False)
    message = SimpleNamespace(
        data=AssistantMessageData(
            content="```python\ndef test_a(): pass\n```",
            message_id="response",
            model="copilot-model",
        )
    )
    usage = SimpleNamespace(
        model_metrics={
            "copilot-model": SimpleNamespace(
                usage=SimpleNamespace(input_tokens=10, output_tokens=5)
            )
        },
        total_premium_request_cost=1.0,
        total_nano_aiu=2_000_000_000.5,
    )
    state.session = SimpleNamespace(
        rpc=SimpleNamespace(
            tools=SimpleNamespace(
                initialize_and_validate=AsyncMock(),
                get_current_metadata=AsyncMock(return_value=SimpleNamespace(tools=[])),
            ),
            usage=SimpleNamespace(get_metrics=AsyncMock(return_value=usage)),
        ),
        send_and_wait=AsyncMock(return_value=message),
    )

    @asynccontextmanager
    async def session_context():
        try:
            yield state.session
        finally:
            state.session_closed = True

    state.client = SimpleNamespace(
        create_session=AsyncMock(side_effect=lambda **kw: session_context())
    )

    @asynccontextmanager
    async def client_context(**options):
        state.client_options = options
        try:
            yield state.client
        finally:
            state.client_closed = True

    def runtime(**options):
        state.runtime_options = options
        state.cwd = Path(options["working_directory"])
        assert state.cwd.is_dir() and not list(state.cwd.iterdir())
        return "fake-runtime"

    monkeypatch.setattr(provider, "CopilotClient", client_context)
    monkeypatch.setattr(provider.RuntimeConnection, "for_spawned_stdio", runtime)
    return state


def settings(**overrides):
    return Settings(llm_provider="copilot-sdk", llm_model="copilot-model", **overrides)


def test_sdk_isolates_context_preserves_auth_and_records_usage(sdk, monkeypatch):
    monkeypatch.setenv("GH_TOKEN", "fake-auth-marker")
    for name in (
        "COPILOT_AGENT_SESSION_ID",
        "COPILOT_PROVIDER_BASE_URL",
        "COPILOT_ALLOW_ALL",
        "ANTHROPIC_API_KEY",
    ):
        monkeypatch.setenv(name, "must-not-inherit")
    client = make_client(settings())
    assert isinstance(client, provider.CopilotSDKClient)
    assert isinstance(make_client(Settings()), ClaudeCLIClient)
    response = client.complete("SYS", "PROMPT")
    assert sdk.client_options == {"mode": "empty", "runtime": "fake-runtime"}
    assert sdk.runtime_options["path"] is None
    env = sdk.runtime_options["env"]
    assert env["GH_TOKEN"] == "fake-auth-marker"
    assert env["COPILOT_HOME"] == str(sdk.cwd / "config")
    assert env["COPILOT_DISABLE_LOGIN_SHELL_ENV"] == "true"
    assert not any(
        name in env
        for name in (
            "COPILOT_AGENT_SESSION_ID",
            "COPILOT_PROVIDER_BASE_URL",
            "COPILOT_ALLOW_ALL",
            "ANTHROPIC_API_KEY",
        )
    )
    options = sdk.client.create_session.call_args.kwargs
    assert options["model"] == "copilot-model"
    assert options["system_message"] == {"mode": "replace", "content": "SYS"}
    assert options["tools"] == {"available_tools": []}
    assert options["enable_config_discovery"] is False
    assert options["instructions"] == {"skip_custom_instructions": True}
    denial = options["permissions"]["on_request"](None, {})
    assert denial.kind == "reject"
    sdk.session.rpc.tools.initialize_and_validate.assert_awaited_once()
    sdk.session.rpc.tools.get_current_metadata.assert_awaited_once()
    sdk.session.send_and_wait.assert_awaited_once_with("PROMPT", timeout=300)
    assert response.text.startswith("```python")
    assert response.model == "copilot-model"
    assert (response.input_tokens, response.output_tokens) == (10, 5)
    assert response.cost_usd is None
    assert response.premium_requests == 1
    assert response.nano_aiu == 2_000_000_000.5
    assert sdk.session_closed and sdk.client_closed
    assert not sdk.cwd.exists()


@pytest.mark.parametrize("tools", [None, ["shell"]])
def test_sdk_refuses_to_send_when_zero_tools_is_not_verified(sdk, tools):
    sdk.session.rpc.tools.get_current_metadata.return_value.tools = tools
    with pytest.raises(LLMError, match="no prompt was sent"):
        make_client(settings()).complete("SYS", "PROMPT")
    sdk.session.send_and_wait.assert_not_awaited()
    assert sdk.session_closed and sdk.client_closed and not sdk.cwd.exists()


@pytest.mark.parametrize("failure", ["missing", "empty", "model", "tools", "usage"])
def test_sdk_rejects_missing_or_incompatible_completions(sdk, failure):
    message = sdk.session.send_and_wait.return_value
    if failure == "missing":
        sdk.session.send_and_wait.return_value = None
    elif failure == "empty":
        message.data.content = ""
    elif failure == "model":
        message.data.model = "other-model"
    elif failure == "tools":
        message.data.tool_requests = [SimpleNamespace(name="shell")]
    else:
        sdk.session.rpc.usage.get_metrics.return_value.model_metrics = {}
    with pytest.raises(LLMError):
        make_client(settings()).complete("SYS", "PROMPT")
    sdk.session.send_and_wait.assert_awaited_once()
    assert sdk.session_closed and sdk.client_closed and not sdk.cwd.exists()


def test_sdk_timeout_cleans_up_without_retrying(sdk):
    async def wait(*args, **kwargs):
        await asyncio.sleep(10)

    sdk.session.send_and_wait.side_effect = wait
    with pytest.raises(LLMError, match="timed out"):
        make_client(settings(llm_timeout_seconds=1)).complete("SYS", "PROMPT")
    sdk.session.send_and_wait.assert_awaited_once()
    assert sdk.session_closed and sdk.client_closed and not sdk.cwd.exists()


@pytest.mark.parametrize("error_type", [OSError, RuntimeError])
def test_sdk_runtime_errors_are_explicit_and_not_retried(sdk, error_type):
    sdk.session.send_and_wait.side_effect = error_type("sensitive diagnostic")
    with pytest.raises(LLMError, match="Check runtime") as error:
        make_client(settings()).complete("SYS", "PROMPT")
    assert "sensitive diagnostic" not in str(error.value)
    sdk.session.send_and_wait.assert_awaited_once()
    assert sdk.session_closed and sdk.client_closed and not sdk.cwd.exists()
