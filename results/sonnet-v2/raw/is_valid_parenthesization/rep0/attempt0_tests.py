from itertools import product

import pytest

from is_valid_parenthesization import is_valid_parenthesization


@pytest.mark.parametrize(
    "parens",
    [
        "",
        "()",
        "()()",
        "(())",
        "()()()",
        "((()))",
        "(()())",
        "(())()",
        "()(())",
        "((()()))()",
        "((())(()))",
        "(((())))(()())",
    ],
)
def test_properly_nested_strings_return_true(parens):
    assert is_valid_parenthesization(parens) is True


@pytest.mark.parametrize(
    "parens",
    [
        "(",
        "((",
        "(((",
        "(()",
        "()(",
        "((())",
        "(()()",
        "()((",
    ],
)
def test_unclosed_opening_parens_return_false(parens):
    assert is_valid_parenthesization(parens) is False


@pytest.mark.parametrize(
    "parens",
    [
        ")",
        "))",
        ")))",
        "())",
        ")()",
        "(()))",
        "()())",
    ],
)
def test_extra_closing_parens_return_false(parens):
    assert is_valid_parenthesization(parens) is False


@pytest.mark.parametrize(
    "parens",
    [
        ")(",
        ")()(",
        "())(",
        "())(()",
        "))((",
        ")))(((",
        "()))((()",
        "(())) (".replace(" ", ""),
        ")(())(",
    ],
)
def test_balanced_counts_in_wrong_order_return_false(parens):
    assert parens.count("(") == parens.count(")")
    assert is_valid_parenthesization(parens) is False


def test_specification_example_valid():
    assert is_valid_parenthesization("((()()))()") is True


def test_specification_example_invalid():
    assert is_valid_parenthesization(")()(") is False


def test_early_violation_is_not_forgiven_by_valid_suffix():
    assert is_valid_parenthesization(")(" + "()" * 20) is False


def test_late_violation_after_valid_prefix():
    assert is_valid_parenthesization("()" * 20 + ")(") is False


@pytest.mark.parametrize("depth", [1, 2, 3, 10, 100, 10_000])
def test_deep_nesting_is_valid(depth):
    assert is_valid_parenthesization("(" * depth + ")" * depth) is True


@pytest.mark.parametrize("depth", [1, 2, 10, 100, 10_000])
def test_deep_nesting_missing_one_close_is_invalid(depth):
    assert is_valid_parenthesization("(" * depth + ")" * (depth - 1)) is False


@pytest.mark.parametrize("depth", [1, 2, 10, 100, 10_000])
def test_deep_nesting_with_one_extra_close_is_invalid(depth):
    assert is_valid_parenthesization("(" * depth + ")" * (depth + 1)) is False


def test_many_sequential_pairs_are_valid():
    assert is_valid_parenthesization("()" * 10_000) is True


def _reduces_to_empty(parens):
    while "()" in parens:
        parens = parens.replace("()", "")
    return parens == ""


@pytest.mark.parametrize("length", range(0, 13))
def test_all_strings_of_length_match_reduction_oracle(length):
    for chars in product("()", repeat=length):
        parens = "".join(chars)
        assert is_valid_parenthesization(parens) is _reduces_to_empty(parens), parens


@pytest.mark.parametrize(
    "length, expected_count",
    [(0, 1), (1, 0), (2, 1), (3, 0), (4, 2), (6, 5), (8, 14), (10, 42)],
)
def test_number_of_valid_strings_is_catalan(length, expected_count):
    count = sum(
        is_valid_parenthesization("".join(chars))
        for chars in product("()", repeat=length)
    )
    assert count == expected_count
