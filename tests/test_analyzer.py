"""Scaffold checks for the analyzer package.

These only confirm the module is importable. Behavioural tests will be added
alongside the AST analyzer implementation.
"""

import importlib


def test_code_analyzer_module_imports():
    module = importlib.import_module("test_agent.analyzer.code_analyzer")
    assert module.__doc__
