"""Tests for the static AST analyzer."""

import pytest

from test_agent.analyzer.code_analyzer import analyze_source, describe

SOURCE = '''import heapq
from collections import deque


def search(items, target, *, strict=False):
    """Find target."""
    for i, x in enumerate(items):
        if x == target and strict:
            return i
    if strict:
        raise ValueError("missing")
    return -1


def fact(n):
    return 1 if n == 0 else n * fact(n - 1)


def gen(xs):
    yield from xs


"""
Old version kept as a string (QuixBugs style).
"""
'''


def test_finds_functions_with_signatures_and_docstrings():
    info = analyze_source(SOURCE, "mod")
    names = [f.name for f in info.functions]
    assert names == ["search", "fact", "gen"]
    search = info.functions[0]
    assert search.signature == "def search(items, target, *, strict=False)"
    assert search.docstring == "Find target."
    assert (search.lineno, search.end_lineno) == (5, 12)


def test_counts_structure():
    search, fact, gen = analyze_source(SOURCE, "mod").functions
    assert search.loops == 1
    assert search.branches == 3  # two ifs plus one `and`
    assert search.raises == ["ValueError"]
    assert fact.is_recursive and fact.branches == 1
    assert gen.is_generator and not search.is_generator


def test_imports_and_string_literals():
    info = analyze_source(SOURCE, "mod")
    assert info.imports == ["import heapq", "from collections import deque"]
    numbered = info.numbered_code()
    assert "Old version" not in numbered
    assert "   5 | def search(items, target, *, strict=False):" in numbered


def test_describe_mentions_key_facts():
    text = describe(analyze_source(SOURCE, "mod"))
    assert "recursive" in text and "generator" in text and "raises ValueError" in text


def test_never_executes_the_code():
    # A module whose import would fail loudly is still analyzed.
    info = analyze_source("raise SystemExit('ran!')\ndef f():\n    return 1\n", "boom")
    assert [f.name for f in info.functions] == ["f"]


def test_syntax_error_propagates():
    with pytest.raises(SyntaxError):
        analyze_source("def broken(:\n", "bad")
