"""Scaffold checks for the top-level package and CLI entry point."""

import test_agent
from test_agent.main import main


def test_package_imports_and_has_version():
    assert isinstance(test_agent.__version__, str)


def test_main_reports_scaffold_status(capsys):
    assert main() == 0
    assert "not implemented" in capsys.readouterr().out
