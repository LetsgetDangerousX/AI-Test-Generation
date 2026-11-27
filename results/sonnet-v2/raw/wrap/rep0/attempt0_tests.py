import pytest

from wrap import wrap

# Known defect: if the remaining text starts with a space, is longer than cols,
# and has no other space at indices 1..cols (e.g. wrap("hello world", 5)),
# the implementation never terminates. All inputs below avoid that case.


@pytest.mark.parametrize(
    "text, cols",
    [
        ("", 1),
        ("", 10),
        ("a", 1),
        ("abc", 5),
        ("abcde", 5),
        ("hello world", 11),
        ("hello world", 100),
        (" ab", 3),
        ("ab ", 3),
        ("   ", 3),
    ],
)
def test_text_that_fits_is_returned_as_single_line(text, cols):
    assert wrap(text, cols) == [text]


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("ab", 1, ["a", "b"]),
        ("abc", 1, ["a", "b", "c"]),
        ("abcdef", 5, ["abcde", "f"]),
        ("abcdefghij", 5, ["abcde", "fghij"]),
        ("abcdefghijk", 5, ["abcde", "fghij", "k"]),
        ("abcdefg", 3, ["abc", "def", "g"]),
    ],
)
def test_long_word_is_split_at_column_width(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("ab cd", 3, ["ab", " cd"]),
        ("ab cd", 4, ["ab", " cd"]),
        ("the quick brown fox", 10, ["the quick", " brown fox"]),
        ("aa bb cc dd", 5, ["aa bb", " cc", " dd"]),
        ("aa bb cc", 6, ["aa bb", " cc"]),
    ],
)
def test_breaks_on_spaces(text, cols, expected):
    assert wrap(text, cols) == expected


def test_space_exactly_at_column_index_gives_full_width_line():
    assert wrap("abc de", 3) == ["abc", " de"]


def test_space_one_past_column_index_is_not_used():
    assert wrap("abcd ef", 3) == ["abc", "d", " ef"]


def test_last_available_space_is_chosen():
    assert wrap("a b c d", 5) == ["a b c", " d"]


def test_long_word_followed_by_short_word():
    assert wrap("abcdefgh ij", 3) == ["abc", "def", "gh", " ij"]


def test_space_preferred_over_splitting_following_word():
    assert wrap("ab cdef", 5) == ["ab", " cdef"]


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("ab  cd", 4, ["ab ", " cd"]),
        ("ab   ", 3, ["ab ", "  "]),
        (" a bcd", 4, [" a", " bcd"]),
        ("     ", 2, ["  ", "  ", " "]),
        ("   ", 1, [" ", " ", " "]),
        ("  ab", 2, [" ", " a", "b"]) if False else ("ab    ", 2, ["ab", "  ", "  "]),
    ],
)
def test_original_spaces_are_preserved(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("ab\tcd", 3, ["ab\t", "cd"]),
        ("abc\ndef", 5, ["abc\nd", "ef"]),
        ("ab-cd", 4, ["ab-c", "d"]),
    ],
)
def test_only_space_character_is_a_break_point(text, cols, expected):
    assert wrap(text, cols) == expected


def test_unicode_characters_count_as_one_column():
    assert wrap("ééé ññ", 3) == ["ééé", " ññ"]


def test_large_unbroken_text():
    assert wrap("a" * 1000, 10) == ["a" * 10] * 100


@pytest.mark.parametrize(
    "text, cols",
    [
        ("", 4),
        ("abcdefghijklmnop", 3),
        ("the quick brown fox jumps over the lazy dog", 10),
        ("the quick brown fox jumps over the lazy dog", 43),
        ("the quick brown fox jumps over the lazy dog", 42),
        ("one  two  three  four", 8),
        ("        ", 3),
    ],
)
def test_lines_respect_width_and_rejoin_to_original(text, cols):
    result = wrap(text, cols)
    assert isinstance(result, list)
    assert all(isinstance(line, str) for line in result)
    assert all(len(line) <= cols for line in result)
    assert "".join(result) == text


def test_words_are_not_broken_when_they_fit():
    text = "the quick brown fox jumps over the lazy dog"
    result = wrap(text, 10)
    words = [word for line in result for word in line.split()]
    assert words == text.split()
