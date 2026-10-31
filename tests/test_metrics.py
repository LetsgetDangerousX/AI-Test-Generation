"""Scaffold checks for the evaluation package.

These only confirm the module is importable. Behavioural tests will be added
alongside the metrics implementation.
"""

import importlib


def test_metrics_module_imports():
    module = importlib.import_module("test_agent.evaluation.metrics")
    assert module.__doc__
