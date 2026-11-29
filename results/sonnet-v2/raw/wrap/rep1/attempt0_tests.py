import pytest

from wrap import wrap


@pytest.mark.parametrize(
    "text, cols",
    [
        ("", 1),
        ("", 5),
        ("a", 1),
        ("abc", 5),
        ("abcde", 5),
        ("hello world", 11),
        ("hello world", 50),
        ("  ab  ", 6),
        ("     ", 5),
    ],
)
def test_text_that_fits_is_returned_as_single_line(text, cols):
    assert wrap(text, cols) == [text]


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("abcdef", 5, ["abcde", "f"]),
        ("abcdefghij", 5, ["abcde", "fghij"]),
        ("abcdefghijk", 5, ["abcde", "fghij", "k"]),
        ("abc", 2, ["ab", "c"]),
        ("abc", 1, ["a", "b", "c"]),
    ],
)
def test_long_word_is_split_at_column_width(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("hello world", 6, ["hello", " world"]),
        ("hello world", 10, ["hello", " world"]),
        ("ab cd", 3, ["ab", " cd"]),
        ("ab cd", 4, ["ab", " cd"]),
    ],
)
def test_breaks_at_space_without_splitting_words(text, cols, expected):
    assert wrap(text, cols) == expected


def test_space_exactly_at_column_index_gives_full_width_line():
    assert wrap("abc de", 3) == ["abc", " de"]


def test_space_just_beyond_column_index_forces_word_split():
    assert wrap("abcd ef", 3) == ["abc", "d", " ef"]


def test_breaks_at_last_available_space():
    assert wrap("a b c d", 5) == ["a b c", " d"]


def test_last_space_at_column_boundary_is_preferred():
    assert wrap("aaa bb cc", 6) == ["aaa bb", " cc"]


def test_wraps_into_multiple_lines():
    assert wrap("aa bb cc dd", 5) == ["aa bb", " cc", " dd"]


def test_long_word_followed_by_short_word():
    assert wrap("abcdefgh ij", 4) == ["abcd", "efgh", " ij"]


def test_double_space_is_preserved_across_break():
    assert wrap("ab  cd", 4) == ["ab ", " cd"]


def test_leading_space_is_preserved():
    assert wrap(" ab cd", 4) == [" ab", " cd"]


def test_trailing_spaces_are_preserved():
    assert wrap("ab   ", 3) == ["ab ", "  "]


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("  ", 1, [" ", " "]),
        ("     ", 2, ["  ", "  ", " "]),
        ("      ", 5, ["     ", " "]),
    ],
)
def test_only_spaces_are_wrapped_and_preserved(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("ab\tcd", 3, ["ab\t", "cd"]),
        ("ab\ncd", 4, ["ab\nc", "d"]),
        ("ab-cd", 4, ["ab-c", "d"]),
    ],
)
def test_only_space_character_is_a_break_point(text, cols, expected):
    assert wrap(text, cols) == expected


def test_large_unbroken_text():
    assert wrap("a" * 1000, 10) == ["a" * 10] * 100


def test_many_short_words():
    text = "ab" + " ab" * 49
    assert wrap(text, 3) == ["ab"] + [" ab"] * 49


@pytest.mark.parametrize(
    "text, cols",
    [
        ("aa bb cc dd ee", 5),
        ("one two six ten", 4),
        ("abcdefghijklmnop", 3),
        ("ab  cd  ef", 4),
        ("the quick brown fox jumps over the lazy dog", 10),
    ],
)
def test_lines_respect_width_and_rejoin_to_original(text, cols):
    result = wrap(text, cols)
    assert isinstance(result, list)
    assert all(len(line) <= cols for line in result)
    assert all(line for line in result)
    assert "".join(result) == text
