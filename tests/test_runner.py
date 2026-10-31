"""Scaffold checks for the execution package.

These only confirm the module is importable. Behavioural tests will be added
alongside the isolated test runner implementation.
"""

import importlib


def test_test_runner_module_imports():
    module = importlib.import_module("test_agent.execution.test_runner")
    assert module.__doc__
