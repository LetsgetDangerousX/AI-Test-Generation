"""Settings: application, execution, and experiment configuration.

Settings are read from ``TEST_AGENT_*`` environment variables (and an optional
``.env`` file) with safe defaults, so nothing requires credentials. Components
receive a ``Settings`` object as an argument instead of reading the
environment themselves. See ``.env.example`` for every variable.
"""

import os
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ENV_PREFIX = "TEST_AGENT_"


@dataclass(frozen=True)
class Settings:
    """Immutable configuration for one run of the agent or an experiment."""

    # LLM. "claude-cli" calls the local Claude Code CLI (`claude -p`), which
    # authenticates with the user's Claude subscription. "copilot-sdk" is opt-in.
    llm_provider: str = "claude-cli"
    llm_model: str = "claude-sonnet-5-5"
    # Excluded from repr so the key is never printed or logged by accident.
    llm_api_key: str | None = field(default=None, repr=False)
    # Optional CLAUDE_CONFIG_DIR for the CLI, e.g. a separate logged-in account.
    claude_config_dir: str | None = None
    # Normally unset: the SDK manages its matching runtime.
    copilot_runtime_path: str | None = None
    llm_timeout_seconds: int = 300

    # Feedback loop: revisions after the first generation (so at most
    # 1 + max_revision_attempts LLM calls per program and repetition).
    max_revision_attempts: int = 3

    # Sandbox limits for generated (untrusted) tests.
    sandbox_image: str = "cs440-test-agent-sandbox:1"
    execution_timeout_seconds: int = 120
    per_test_timeout_seconds: int = 3
    sandbox_memory: str = "512m"
    sandbox_cpus: float = 1.0
    sandbox_pids: int = 64

    # Mutation analysis: mutants per program (0 disables) and parallel runs.
    max_mutants: int = 30
    mutation_workers: int = 4

    # Experiment.
    random_seed: int = 42
    repetitions: int = 3
    workers: int = 4
    results_dir: Path = Path("results")

    def to_record(self) -> dict:
        """Serializable settings for result logs (never includes the API key)."""
        record = asdict(self)
        record.pop("llm_api_key")
        record["results_dir"] = str(self.results_dir)
        return record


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

    d = Settings()
    return Settings(
        llm_provider=get("LLM_PROVIDER") or d.llm_provider,
        llm_model=get("LLM_MODEL") or d.llm_model,
        llm_api_key=get("LLM_API_KEY"),
        claude_config_dir=get("CLAUDE_CONFIG_DIR"),
        copilot_runtime_path=get("COPILOT_RUNTIME_PATH"),
        llm_timeout_seconds=int(get("LLM_TIMEOUT_SECONDS") or d.llm_timeout_seconds),
        max_revision_attempts=int(
            get("MAX_REVISION_ATTEMPTS") or d.max_revision_attempts
        ),
        sandbox_image=get("SANDBOX_IMAGE") or d.sandbox_image,
        execution_timeout_seconds=int(
            get("EXECUTION_TIMEOUT_SECONDS") or d.execution_timeout_seconds
        ),
        per_test_timeout_seconds=int(
            get("PER_TEST_TIMEOUT_SECONDS") or d.per_test_timeout_seconds
        ),
        sandbox_memory=get("SANDBOX_MEMORY") or d.sandbox_memory,
        sandbox_cpus=float(get("SANDBOX_CPUS") or d.sandbox_cpus),
        sandbox_pids=int(get("SANDBOX_PIDS") or d.sandbox_pids),
        max_mutants=int(
            d.max_mutants if get("MAX_MUTANTS") is None else get("MAX_MUTANTS")
        ),
        mutation_workers=int(get("MUTATION_WORKERS") or d.mutation_workers),
        random_seed=int(get("RANDOM_SEED") or d.random_seed),
        repetitions=int(get("REPETITIONS") or d.repetitions),
        workers=int(get("WORKERS") or d.workers),
        results_dir=Path(get("RESULTS_DIR") or d.results_dir),
    )
