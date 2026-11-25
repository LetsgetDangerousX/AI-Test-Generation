"""Optional Copilot SDK provider; imported only when explicitly selected."""

import asyncio
import os
import tempfile
import time
from pathlib import Path

from copilot import CopilotClient, JsonRpcError, RuntimeConnection
from copilot.rpc import PermissionDecisionReject
from copilot.session_events import AssistantMessageData

from test_agent.agent.llm import LLMError, LLMResponse
from test_agent.config.settings import Settings


class CopilotSDKClient:
    """Make tool-free completions using supported Copilot authentication."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _env(self, cwd: str) -> dict[str, str]:
        # Retain supported authentication, not enclosing-session or BYOK routing.
        allowed = {
            "PATH",
            "PATHEXT",
            "SYSTEMROOT",
            "WINDIR",
            "COMSPEC",
            "TEMP",
            "TMP",
            "HOME",
            "USERPROFILE",
            "APPDATA",
            "LOCALAPPDATA",
            "COPILOT_GITHUB_TOKEN",
            "GH_TOKEN",
            "GITHUB_TOKEN",
            "GH_HOST",
            "COPILOT_GH_HOST",
            "HTTP_PROXY",
            "HTTPS_PROXY",
            "NO_PROXY",
            "SSL_CERT_FILE",
            "SSL_CERT_DIR",
        }
        env = {k: v for k, v in os.environ.items() if k.upper() in allowed}
        env.update(
            COPILOT_HOME=str(Path(cwd) / "config"),
            COPILOT_DISABLE_LOGIN_SHELL_ENV="true",
        )
        return env

    def complete(self, system: str, prompt: str) -> LLMResponse:
        """Complete once, bounding runtime startup, inference, and accounting."""
        try:
            return asyncio.run(self._complete(system, prompt))
        except TimeoutError as exc:
            raise LLMError("Copilot SDK timed out.") from exc
        except LLMError:
            raise
        except (OSError, JsonRpcError, RuntimeError) as exc:
            raise LLMError(
                "Copilot SDK failed. Check runtime installation, authentication, "
                "and model access."
            ) from exc

    async def _complete(self, system: str, prompt: str) -> LLMResponse:
        start = time.monotonic()
        async with asyncio.timeout(self.settings.llm_timeout_seconds):
            with tempfile.TemporaryDirectory(prefix="ta-copilot-") as cwd:
                runtime = RuntimeConnection.for_spawned_stdio(
                    path=self.settings.copilot_runtime_path,
                    env=self._env(cwd),
                    working_directory=cwd,
                    base_directory=str(Path(cwd) / "config"),
                )
                async with (
                    CopilotClient(mode="empty", runtime=runtime) as client,
                    await client.create_session(
                        model=self.settings.llm_model,
                        system_message={"mode": "replace", "content": system},
                        working_directory=cwd,
                        tools={"available_tools": []},
                        permissions={
                            "on_request": lambda _request, _invocation: (
                                PermissionDecisionReject(
                                    feedback="This provider never authorizes tools."
                                )
                            )
                        },
                        enable_config_discovery=False,
                        instructions={"skip_custom_instructions": True},
                        events={"streaming": False},
                    ) as session,
                ):
                    await session.rpc.tools.initialize_and_validate()
                    metadata = await session.rpc.tools.get_current_metadata()
                    if metadata.tools != []:
                        raise LLMError(
                            "Copilot tool isolation could not be verified; "
                            "no prompt was sent."
                        )
                    message = await session.send_and_wait(
                        prompt, timeout=self.settings.llm_timeout_seconds
                    )
                    if (
                        message is None
                        or not isinstance(message.data, AssistantMessageData)
                        or not message.data.content.strip()
                        or message.data.tool_requests
                    ):
                        raise LLMError(
                            "Copilot did not return a nonempty, tool-free response."
                        )
                    if message.data.model != self.settings.llm_model:
                        raise LLMError(
                            "Copilot response model differs from the requested model."
                        )
                    usage = await session.rpc.usage.get_metrics()
                    if not usage.model_metrics:
                        raise LLMError("Copilot did not report model usage.")
                    return LLMResponse(
                        text=message.data.content,
                        model=message.data.model,
                        input_tokens=sum(
                            m.usage.input_tokens for m in usage.model_metrics.values()
                        ),
                        output_tokens=sum(
                            m.usage.output_tokens for m in usage.model_metrics.values()
                        ),
                        cost_usd=None,
                        duration_seconds=time.monotonic() - start,
                        premium_requests=usage.total_premium_request_cost,
                        nano_aiu=usage.total_nano_aiu,
                    )
