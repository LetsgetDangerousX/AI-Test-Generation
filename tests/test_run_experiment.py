"""Offline tests for experiment startup failures."""

import pytest
from scripts import run_experiment

from test_agent.config.settings import Settings


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        ("missing-cli", "Docker executable not found"),
        ("missing-image", "docker build -t"),
    ],
)
def test_missing_docker_prerequisites_stop_before_llm(
    monkeypatch, tmp_path, capsys, failure, message
):
    monkeypatch.setattr(
        run_experiment, "load_settings", lambda: Settings(results_dir=tmp_path)
    )

    def image_id(self):
        if failure == "missing-cli":
            raise FileNotFoundError(2, "No such file", "docker")
        return None

    def unexpected_client(settings):
        raise AssertionError("Startup failure must not call the LLM")

    monkeypatch.setattr(run_experiment.SandboxRunner, "image_id", image_id)
    monkeypatch.setattr(run_experiment, "make_client", unexpected_client)
    assert run_experiment.main(["--run-id", "pilot"]) == 1
    assert message in capsys.readouterr().err
    assert not (tmp_path / "pilot" / "records.jsonl").exists()
