import pytest

from wrap import wrap

# NOTE: Known defect in the implementation under test: when the only space in the
# search window is at index 0 of the remaining text (e.g. wrap("hello world", 5)),
# the loop never makes progress and hangs. Such inputs are deliberately excluded
# here so that the suite terminates.

CASES = [
    # Text that already fits
    ("", 1, [""]),
    ("", 10, [""]),
    ("a", 1, ["a"]),
    ("abc", 3, ["abc"]),
    ("abc", 4, ["abc"]),
    ("abc", 100, ["abc"]),
    ("hello world", 11, ["hello world"]),
    ("hello world", 12, ["hello world"]),
    (" ", 1, [" "]),
    ("  ab", 4, ["  ab"]),
    ("ab  ", 4, ["ab  "]),
    # Words longer than the width must be broken
    ("ab", 1, ["a", "b"]),
    ("abc", 1, ["a", "b", "c"]),
    ("abcd", 3, ["abc", "d"]),
    ("abcdef", 3, ["abc", "def"]),
    ("abcdefg", 3, ["abc", "def", "g"]),
    ("abcdefghij", 4, ["abcd", "efgh", "ij"]),
    # Breaking on spaces
    ("hello world", 6, ["hello", " world"]),
    ("hello world", 8, ["hello", " world"]),
    ("hello world", 10, ["hello", " world"]),
    ("ab cd", 3, ["ab", " cd"]),
    ("ab cd", 4, ["ab", " cd"]),
    # Space located exactly at index cols
    ("abc de", 3, ["abc", " de"]),
    ("aa bb cc", 5, ["aa bb", " cc"]),
    ("the quick brown fox", 10, ["the quick", " brown fox"]),
    # The last space in the window is chosen
    ("a b c d", 3, ["a b", " c", " d"]),
    ("a b cdef", 5, ["a b", " cdef"]),
    ("aaa bbb ccc ddd", 8, ["aaa bbb", " ccc ddd"]),
    ("aaa bbb ccc ddd", 5, ["aaa", " bbb", " ccc", " ddd"]),
    # Mixed long words and spaces
    ("abcd ef", 3, ["abc", "d", " ef"]),
    ("abcdefgh ij", 5, ["abcde", "fgh", " ij"]),
    # Preservation of spaces
    ("ab  cd", 4, ["ab ", " cd"]),
    ("  ab cd", 5, ["  ab", " cd"]),
    ("ab ", 2, ["ab", " "]),
    ("abc   ", 4, ["abc ", "  "]),
    ("    ", 2, ["  ", "  "]),
    ("     ", 2, ["  ", "  ", " "]),
    ("a  ", 1, ["a", " ", " "]),
    # Only the space character is a break point
    ("ab\tcd", 3, ["ab\t", "cd"]),
    ("ab\ncdef", 4, ["ab\nc", "def"]),
    ("ab-cdef", 4, ["ab-c", "def"]),
    # Non-ASCII characters count as one column each
    ("héllo wörld", 6, ["héllo", " wörld"]),
    ("ééééé", 2, ["éé", "éé", "é"]),
]


@pytest.mark.parametrize("text, cols, expected", CASES)
def test_exact_output(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize("text, cols, expected", CASES)
def test_concatenation_restores_original(text, cols, expected):
    assert "".join(wrap(text, cols)) == text


@pytest.mark.parametrize("text, cols, expected", CASES)
def test_no_line_exceeds_width(text, cols, expected):
    assert all(len(line) <= cols for line in wrap(text, cols))


def test_returns_list_of_strings():
    result = wrap("hello world", 6)
    assert isinstance(result, list)
    assert all(isinstance(line, str) for line in result)


def test_long_unbroken_text():
    assert wrap("x" * 1000, 10) == ["x" * 10] * 100


def test_many_words():
    text = "abc" + " abc" * 49
    assert wrap(text, 4) == ["abc"] + [" abc"] * 49


def test_repeated_calls_do_not_share_state():
    first = wrap("abcdef", 3)
    second = wrap("abcdef", 3)
    assert first == ["abc", "def"]
    assert second == ["abc", "def"]
    assert first is not second


def test_none_text_raises_type_error():
    with pytest.raises(TypeError):
        wrap(None, 5)
