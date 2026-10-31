"""Scaffold checks for the agent package (test generator and feedback loop).

These only confirm the modules are importable. Behavioural tests will be added
alongside each implementation.
"""

import importlib

import pytest


@pytest.mark.parametrize(
    "module_name",
    ["test_agent.agent.test_generator", "test_agent.agent.feedback_loop"],
)
def test_agent_modules_import(module_name):
    module = importlib.import_module(module_name)
    assert module.__doc__
