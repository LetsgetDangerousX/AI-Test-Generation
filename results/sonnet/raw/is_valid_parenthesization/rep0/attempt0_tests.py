import pytest

from is_valid_parenthesization import is_valid_parenthesization


@pytest.mark.parametrize("s", [
    "",
    "()",
    "(())",
    "()()",
    "((()()))()",
    "(()())",
    "((((()))))",
    "()()()()",
    "(()(()))",
])
def test_valid(s):
    assert is_valid_parenthesization(s) is True


@pytest.mark.parametrize("s", [
    ")(",
    ")()(",
    "(",
    ")",
    "((",
    "))",
    "(()",
    "())",
    "())(",
    "()())(",
    "(()))(()",
    "((())",
    "(()))",
    ")))(((",
    "()(",
    "())()",
])
def test_invalid(s):
    assert is_valid_parenthesization(s) is False


def test_unbalanced_but_equal_counts_going_negative():
    assert is_valid_parenthesization("())(()") is False


def test_negative_then_recovering_counts():
    # depth hits -1 early, ends at 0 overall
    assert is_valid_parenthesization(")(") is False
    assert is_valid_parenthesization("))(()(") is False


def test_deep_nesting():
    n = 5000
    assert is_valid_parenthesization("(" * n + ")" * n) is True
    assert is_valid_parenthesization("(" * n + ")" * (n - 1)) is False
    assert is_valid_parenthesization("(" * (n - 1) + ")" * n) is False


def test_long_repeated():
    assert is_valid_parenthesization("()" * 10000) is True
    assert is_valid_parenthesization("()" * 10000 + ")") is False
    assert is_valid_parenthesization("()" * 10000 + "(") is False


def test_unclosed_at_end_only():
    assert is_valid_parenthesization("()()(") is False
    assert is_valid_parenthesization("(()()") is False
