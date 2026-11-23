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
    "()))((",
    "(()))(",
    "((())",
    "()(",
    "())()",
    ")()",
    "(()()",
])
def test_invalid(s):
    assert is_valid_parenthesization(s) is False


def test_balanced_count_but_wrong_order():
    assert is_valid_parenthesization("))((") is False
    assert is_valid_parenthesization("())(()") is False


def test_negative_dips_then_recovers():
    # depth goes -1 then back to 0: must be False
    assert is_valid_parenthesization(")(") is False
    assert is_valid_parenthesization("()" + ")(" + "()") is False


def test_long_valid():
    assert is_valid_parenthesization("(" * 5000 + ")" * 5000) is True
    assert is_valid_parenthesization("()" * 5000) is True


def test_long_invalid():
    assert is_valid_parenthesization("(" * 5000 + ")" * 4999) is False
    assert is_valid_parenthesization("(" * 4999 + ")" * 5000) is False


def test_returns_bool():
    assert isinstance(is_valid_parenthesization("()"), bool)
    assert isinstance(is_valid_parenthesization("("), bool)
    assert isinstance(is_valid_parenthesization(")"), bool)
