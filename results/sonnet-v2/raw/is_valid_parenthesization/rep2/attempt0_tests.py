from itertools import product

import pytest

from is_valid_parenthesization import is_valid_parenthesization


def test_spec_example_nested():
    assert is_valid_parenthesization('((()()))()') is True


def test_spec_example_wrong_order():
    assert is_valid_parenthesization(')()(') is False


def test_empty_string_is_valid():
    assert is_valid_parenthesization('') is True


@pytest.mark.parametrize(
    "parens",
    [
        "()",
        "()()",
        "(())",
        "()()()",
        "(()())",
        "((()))",
        "(())()",
        "()(())",
        "((())(()))",
    ],
)
def test_valid_strings(parens):
    assert is_valid_parenthesization(parens) is True


@pytest.mark.parametrize(
    "parens",
    [
        "(",
        "((",
        "(((",
        "(()",
        "()(",
        "(()()",
        "((())",
    ],
)
def test_unclosed_openers_are_invalid(parens):
    assert is_valid_parenthesization(parens) is False


@pytest.mark.parametrize(
    "parens",
    [
        ")",
        "))",
        ")))",
        "())",
        "()))",
        "(()))",
    ],
)
def test_extra_closers_are_invalid(parens):
    assert is_valid_parenthesization(parens) is False


@pytest.mark.parametrize(
    "parens",
    [
        ")(",
        "))((",
        "())(",
        ")()",
        ")(()",
        "())(()",
        "()()) (".replace(" ", ""),
        "(()))(()",
    ],
)
def test_closer_before_matching_opener_is_invalid(parens):
    assert is_valid_parenthesization(parens) is False


def test_early_violation_not_repaired_by_valid_suffix():
    assert is_valid_parenthesization(")(" + "()" * 10) is False


def test_violation_at_end_after_valid_prefix():
    assert is_valid_parenthesization("()" * 10 + ")(") is False


@pytest.mark.parametrize("depth", [1, 2, 10, 1000, 100000])
def test_deeply_nested_is_valid(depth):
    assert is_valid_parenthesization("(" * depth + ")" * depth) is True


@pytest.mark.parametrize("depth", [1, 2, 10, 1000, 100000])
def test_deeply_nested_missing_one_closer(depth):
    assert is_valid_parenthesization("(" * depth + ")" * (depth - 1)) is False


@pytest.mark.parametrize("depth", [1, 2, 10, 1000, 100000])
def test_deeply_nested_with_one_extra_closer(depth):
    assert is_valid_parenthesization("(" * depth + ")" * (depth + 1)) is False


def test_long_sequence_of_pairs_is_valid():
    assert is_valid_parenthesization("()" * 50000) is True


def _reference(parens):
    while "()" in parens:
        parens = parens.replace("()", "")
    return parens == ""


@pytest.mark.parametrize("length", range(0, 13))
def test_all_strings_of_given_length_match_reference(length):
    for chars in product("()", repeat=length):
        parens = "".join(chars)
        assert is_valid_parenthesization(parens) is _reference(parens), parens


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


@pytest.mark.parametrize("bad_input", [None, 5])
def test_non_iterable_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        is_valid_parenthesization(bad_input)
