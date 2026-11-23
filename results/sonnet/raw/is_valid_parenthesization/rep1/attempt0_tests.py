import pytest
from is_valid_parenthesization import is_valid_parenthesization


@pytest.mark.parametrize("s", [
    "",
    "()",
    "()()",
    "(())",
    "((()()))()",
    "((((()))))",
    "()(())()",
    "(()())",
    "(" * 50 + ")" * 50,
    "()" * 100,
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
    "()(",
    "())(",
    "(()))(",
    "(" * 50 + ")" * 49,
    "(" * 49 + ")" * 50,
    "())(()",
    ")))(((",
    "()))((()",
])
def test_invalid(s):
    assert is_valid_parenthesization(s) is False


def test_negative_depth_midway_but_balanced_total():
    assert is_valid_parenthesization("())(") is False
    assert is_valid_parenthesization(")(") is False


def test_unclosed_at_end():
    assert is_valid_parenthesization("()(()") is False


def test_extra_close_at_end():
    assert is_valid_parenthesization("(()))") is False


def test_returns_bool():
    assert isinstance(is_valid_parenthesization("()"), bool)
    assert isinstance(is_valid_parenthesization("("), bool)
    assert isinstance(is_valid_parenthesization(""), bool)
