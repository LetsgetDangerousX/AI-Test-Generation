from itertools import product

import pytest

from is_valid_parenthesization import is_valid_parenthesization


def _reference(parens):
    """Independent oracle: repeatedly cancel adjacent '()' pairs."""
    while "()" in parens:
        parens = parens.replace("()", "")
    return parens == ""


def _all_strings(length):
    return ("".join(chars) for chars in product("()", repeat=length))


@pytest.mark.parametrize(
    "parens, expected",
    [
        ("((()()))()", True),
        (")()(", False),
    ],
)
def test_specification_examples(parens, expected):
    assert is_valid_parenthesization(parens) is expected


def test_empty_string_is_valid():
    assert is_valid_parenthesization("") is True


@pytest.mark.parametrize(
    "parens",
    [
        "()",
        "()()",
        "(())",
        "()()()",
        "((()))",
        "(()())",
        "()(())",
        "(())()",
        "((())())(()())",
    ],
)
def test_properly_nested_strings(parens):
    assert is_valid_parenthesization(parens) is True


@pytest.mark.parametrize(
    "parens",
    [
        "(",
        "((",
        "(((",
        "(()",
        "()(",
        "((()",
        "(()()",
        "()((",
    ],
)
def test_unclosed_open_parens_are_invalid(parens):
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
def test_excess_close_parens_are_invalid(parens):
    assert is_valid_parenthesization(parens) is False


@pytest.mark.parametrize(
    "parens",
    [
        ")(",
        "())(",
        ")(()",
        "())(()",
        "()))((",
        "))((",
        "(()))(()",
    ],
)
def test_balanced_counts_but_wrong_order_are_invalid(parens):
    assert parens.count("(") == parens.count(")")
    assert is_valid_parenthesization(parens) is False


def test_accepts_list_of_characters():
    assert is_valid_parenthesization(["(", "(", ")", ")"]) is True
    assert is_valid_parenthesization([")", "("]) is False


@pytest.mark.parametrize("depth", [1, 2, 10, 1000, 100000])
def test_deep_nesting_is_valid(depth):
    assert is_valid_parenthesization("(" * depth + ")" * depth) is True


@pytest.mark.parametrize("depth", [1, 2, 10, 1000, 100000])
def test_deep_nesting_missing_one_close_is_invalid(depth):
    assert is_valid_parenthesization("(" * depth + ")" * (depth - 1)) is False


@pytest.mark.parametrize("depth", [1, 2, 10, 1000, 100000])
def test_deep_nesting_with_one_extra_close_is_invalid(depth):
    assert is_valid_parenthesization("(" * depth + ")" * (depth + 1)) is False


def test_long_sequence_of_pairs_is_valid():
    assert is_valid_parenthesization("()" * 50000) is True


def test_early_violation_in_long_string_is_invalid():
    assert is_valid_parenthesization(")(" + "()" * 50000) is False


def test_late_violation_in_long_string_is_invalid():
    assert is_valid_parenthesization("()" * 50000 + ")(") is False


@pytest.mark.parametrize("length", range(0, 13))
def test_exhaustive_against_reference(length):
    for parens in _all_strings(length):
        assert is_valid_parenthesization(parens) is _reference(parens), parens


@pytest.mark.parametrize(
    "length, expected_count",
    [
        (0, 1),
        (1, 0),
        (2, 1),
        (3, 0),
        (4, 2),
        (5, 0),
        (6, 5),
        (8, 14),
        (10, 42),
    ],
)
def test_number_of_valid_strings_is_catalan(length, expected_count):
    count = sum(
        1 for parens in _all_strings(length) if is_valid_parenthesization(parens)
    )
    assert count == expected_count


@pytest.mark.parametrize("bad_input", [None, 5])
def test_non_iterable_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        is_valid_parenthesization(bad_input)
