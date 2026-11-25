"""Tests for configuration loading. No credentials are required."""

from pathlib import Path

from test_agent.config.settings import Settings, load_settings


def test_defaults_load_without_credentials():
    settings = load_settings({})
    assert settings == Settings()
    assert settings.llm_api_key is None
    assert settings.results_dir == Path("results")


def test_empty_values_are_treated_as_unset():
    settings = load_settings(
        {"TEST_AGENT_LLM_API_KEY": "", "TEST_AGENT_RANDOM_SEED": ""}
    )
    assert settings.llm_api_key is None
    assert settings.random_seed == 42


def test_values_are_read_from_environment():
    settings = load_settings(
        {
            "TEST_AGENT_LLM_MODEL": "example-model",
            "TEST_AGENT_MAX_REVISION_ATTEMPTS": "5",
            "TEST_AGENT_EXECUTION_TIMEOUT_SECONDS": "10",
        }
    )
    assert settings.llm_model == "example-model"
    assert settings.max_revision_attempts == 5
    assert settings.execution_timeout_seconds == 10


def test_api_key_is_not_in_repr():
    settings = load_settings({"TEST_AGENT_LLM_API_KEY": "placeholder-not-a-real-key"})
    assert "placeholder-not-a-real-key" not in repr(settings)


def test_copilot_can_be_selected_locally_without_changing_defaults():
    settings = load_settings(
        {
            "TEST_AGENT_LLM_PROVIDER": "copilot-sdk",
            "TEST_AGENT_LLM_MODEL": "copilot-model",
            "TEST_AGENT_COPILOT_RUNTIME_PATH": "custom-runtime",
        }
    )
    assert settings.llm_provider == "copilot-sdk"
    assert settings.llm_model == "copilot-model"
    assert settings.copilot_runtime_path == "custom-runtime"
    assert load_settings({}).llm_provider == "claude-cli"
