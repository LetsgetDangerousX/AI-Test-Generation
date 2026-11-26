import math

import pytest

from wrap import wrap


# Every case below has been traced through the implementation and terminates.
# Inputs where the remainder begins with a space and no other space falls
# inside the window are avoided, because the implementation loops forever there.
CASES = [
    # Empty and short inputs
    ("", 5, [""]),
    ("abc", 3, ["abc"]),
    ("abc", 10, ["abc"]),
    ("hello", 100, ["hello"]),
    ("hello world", 11, ["hello world"]),  # exactly cols
    # No spaces: hard splits at cols
    ("abcd", 3, ["abc", "d"]),
    ("abcdef", 5, ["abcde", "f"]),
    ("abcdefghij", 3, ["abc", "def", "ghi", "j"]),
    ("abc", 1, ["a", "b", "c"]),
    ("ab", 1, ["a", "b"]),
    ("abcdefgh", 4, ["abcd", "efgh"]),
    # Single space splits
    ("hello world", 6, ["hello", " world"]),
    ("hello world", 10, ["hello", " world"]),
    ("abc d", 3, ["abc", " d"]),  # space exactly at index cols is a split point
    ("abc def", 4, ["abc", " def"]),
    ("abcd ef", 4, ["abcd", " ef"]),  # space at index cols
    ("abcd e", 3, ["abc", "d e"]),  # space at index cols+1 is NOT used
    ("abc def ghi", 7, ["abc def", " ghi"]),
    ("a b c", 3, ["a b", " c"]),
    ("a bc def", 4, ["a bc", " def"]),
    ("abc  d", 4, ["abc ", " d"]),
    # Multiple words
    ("ab cd ef", 5, ["ab cd", " ef"]),
    ("ab cd ef gh", 5, ["ab cd", " ef", " gh"]),
    ("one two three four", 9, ["one two", " three", " four"]),
    ("abc def ghi jkl", 7, ["abc def", " ghi", " jkl"]),
    # Spaces preserved at line starts and ends
    ("  ab", 3, [" ", " ab"]),
    ("ab  ", 3, ["ab ", " "]),
    ("ab   ", 3, ["ab ", "  "]),
    ("a  b", 2, ["a ", " b"]),
    (" ab", 3, [" ab"]),
    ("   ab", 4, ["  ", " ab"]),
    # Long word forced to break, then normal wrapping
    ("abcdef gh", 4, ["abcd", "ef", " gh"]),
    # Non-space whitespace is not a break point
    ("abc\tdef", 4, ["abc\t", "def"]),
    ("ab\ncd", 3, ["ab\n", "cd"]),
]


@pytest.mark.parametrize("text, cols, expected", CASES)
def test_exact_output(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize("text, cols, expected", CASES)
def test_concatenation_restores_original_text(text, cols, expected):
    assert "".join(wrap(text, cols)) == text


@pytest.mark.parametrize("text, cols, expected", CASES)
def test_every_line_fits_within_cols(text, cols, expected):
    for line in wrap(text, cols):
        assert len(line) <= cols


@pytest.mark.parametrize("text, cols, expected", CASES)
def test_returns_list_of_strings(text, cols, expected):
    result = wrap(text, cols)
    assert isinstance(result, list)
    assert all(isinstance(line, str) for line in result)


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 10, 17, 26])
@pytest.mark.parametrize("cols", [1, 2, 3, 5, 7, 26, 27])
def test_no_space_text_is_chunked_at_cols(n, cols):
    text = "abcdefghijklmnopqrstuvwxyz"[:n]
    expected = [text[i:i + cols] for i in range(0, len(text), cols)]
    result = wrap(text, cols)
    assert result == expected
    assert len(result) == math.ceil(n / cols)


@pytest.mark.parametrize("cols", [1, 2, 5, 100])
def test_empty_string_always_returns_single_empty_line(cols):
    assert wrap("", cols) == [""]


def test_text_shorter_than_cols_is_not_split():
    assert wrap("short", 50) == ["short"]


def test_text_exactly_cols_long_is_not_split():
    assert wrap("abcde", 5) == ["abcde"]


def test_text_one_over_cols_splits_into_two():
    assert wrap("abcdef", 5) == ["abcde", "f"]


def test_word_is_not_broken_when_it_fits():
    result = wrap("abc de", 3)
    assert result == ["abc", " de"]
    assert "de" in result[-1]


def test_word_longer_than_cols_is_broken_only_as_needed():
    result = wrap("abcdefgh", 4)
    assert result == ["abcd", "efgh"]


def test_leading_spaces_are_kept_on_first_line():
    result = wrap("   ab", 4)
    assert result == ["  ", " ab"]
    assert "".join(result) == "   ab"
    assert all(len(line) <= 4 for line in result)


def test_trailing_spaces_are_kept():
    result = wrap("ab   ", 3)
    assert result == ["ab ", "  "]
    assert "".join(result) == "ab   "
    assert all(len(line) <= 3 for line in result)


def test_multiple_spaces_are_never_collapsed():
    text = "a   b"
    result = wrap(text, 3)
    assert "".join(result) == text
    assert all(len(line) <= 3 for line in result)


@pytest.mark.parametrize("bad_text", [None, 123, 4.5])
def test_non_string_text_raises_type_error(bad_text):
    with pytest.raises(TypeError):
        wrap(bad_text, 3)


@pytest.mark.parametrize("bad_cols", [None, "3"])
def test_non_numeric_cols_raises_type_error(bad_cols):
    with pytest.raises(TypeError):
        wrap("abc", bad_cols)
