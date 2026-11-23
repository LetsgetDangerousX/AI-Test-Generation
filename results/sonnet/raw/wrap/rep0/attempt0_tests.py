import pytest

from wrap import wrap


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("", 5, [""]),
        ("abc", 3, ["abc"]),
        ("abc", 10, ["abc"]),
        ("hello world", 11, ["hello world"]),
        ("hello world", 20, ["hello world"]),
        ("   ", 5, ["   "]),
        ("a", 1, ["a"]),
    ],
)
def test_no_wrap_needed(text, cols, expected):
    assert wrap(text, cols) == expected


def test_returns_list():
    assert isinstance(wrap("abc def", 3 + 4), list)


def test_break_on_space():
    assert wrap("hello world", 6) == ["hello", " world"]


def test_space_exactly_at_index_cols():
    assert wrap("abc d", 3) == ["abc", " d"]


def test_break_at_last_space_within_limit():
    assert wrap("aa bb cc", 5) == ["aa bb", " cc"]


def test_break_at_earlier_space():
    assert wrap("aa bb cc", 4) == ["aa", " bb", " cc"]


def test_single_char_words():
    assert wrap("a b c d", 3) == ["a b", " c", " d"]


def test_long_word_split_evenly():
    assert wrap("abcdef", 3) == ["abc", "def"]


def test_long_word_split_with_remainder():
    assert wrap("abcdefg", 3) == ["abc", "def", "g"]


def test_cols_one():
    assert wrap("abc", 1) == ["a", "b", "c"]


def test_long_word_then_space():
    assert wrap("abcdefgh ij", 4) == ["abcd", "efgh", " ij"]


def test_multiple_spaces_preserved():
    assert wrap("a  b", 3) == ["a ", " b"]


def test_trailing_spaces_preserved():
    assert wrap("ab  ", 3) == ["ab ", " "]


@pytest.mark.parametrize(
    "text, cols",
    [
        ("hello world", 6),
        ("aa bb cc", 5),
        ("aa bb cc", 4),
        ("a b c d", 3),
        ("abcdefg", 3),
        ("abcdefgh ij", 4),
        ("a  b", 3),
        ("ab  ", 3),
        ("abc", 1),
    ],
)
def test_concatenation_and_length_invariants(text, cols):
    lines = wrap(text, cols)
    assert "".join(lines) == text
    assert all(len(line) <= cols for line in lines)
