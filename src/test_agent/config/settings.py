"""Settings: application, execution, and experiment configuration.

Status: minimal. Settings can be loaded from environment variables (and an
optional ``.env`` file) with safe defaults, so nothing requires credentials.

Future responsibilities:
    * Validate required settings once an LLM provider is chosen (for example,
      require an API key only when a real provider is selected).
    * Configure model selection.
    * Configure execution limits for the isolated test runner.
    * Configure experiment settings (benchmark selection, seeds, output paths).

Environment variables are prefixed with ``TEST_AGENT_``; see ``.env.example``.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ENV_PREFIX = "TEST_AGENT_"


@dataclass(frozen=True)
class Settings:
    """Immutable configuration for one run of the agent or an experiment."""

    llm_provider: str | None = None
    llm_model: str | None = None
    # Excluded from repr so the key is never printed or logged by accident.
    llm_api_key: str | None = field(default=None, repr=False)
    max_revision_attempts: int = 3
    execution_timeout_seconds: int = 30
    random_seed: int = 42
    results_dir: Path = Path("results")


def load_settings(
    environ: Mapping[str, str] | None = None, *, load_env_file: bool = True
) -> Settings:
    """Build ``Settings`` from environment variables, falling back to defaults.

    Args:
        environ: Mapping to read from. Defaults to ``os.environ``. Pass an
            explicit mapping in tests for deterministic results.
        load_env_file: When reading ``os.environ``, first load a ``.env`` file
            if one exists. Existing environment variables take precedence.
    """
    if environ is None:
        if load_env_file:
            load_dotenv(override=False)
        environ = os.environ

    def get(name: str) -> str | None:
        # Empty strings (as in .env.example) are treated as unset.
        return environ.get(ENV_PREFIX + name) or None

    defaults = Settings()
    return Settings(
        llm_provider=get("LLM_PROVIDER"),
        llm_model=get("LLM_MODEL"),
        llm_api_key=get("LLM_API_KEY"),
        max_revision_attempts=int(
            get("MAX_REVISION_ATTEMPTS") or defaults.max_revision_attempts
        ),
        execution_timeout_seconds=int(
            get("EXECUTION_TIMEOUT_SECONDS") or defaults.execution_timeout_seconds
        ),
        random_seed=int(get("RANDOM_SEED") or defaults.random_seed),
        results_dir=Path(get("RESULTS_DIR") or defaults.results_dir),
    )
