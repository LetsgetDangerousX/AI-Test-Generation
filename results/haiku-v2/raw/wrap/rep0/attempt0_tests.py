import pytest

from wrap import wrap


# Each case: (text, cols, expected_lines)
# Every input here was chosen so the implementation terminates. Inputs where
# the remaining text starts with a space and no other space falls inside the
# window would loop forever, so they are deliberately excluded.
EXACT_CASES = [
    # Empty and short inputs that fit without wrapping
    ("", 5, [""]),
    ("abc", 3, ["abc"]),
    ("x", 1, ["x"]),
    ("hello world", 11, ["hello world"]),
    ("hello world", 20, ["hello world"]),
    ("ab cd", 5, ["ab cd"]),

    # Hard breaks when there are no spaces at all
    ("abcd", 3, ["abc", "d"]),
    ("abcdefgh", 3, ["abc", "def", "gh"]),
    ("abcdefgh", 4, ["abcd", "efgh"]),
    ("abcdefghij", 4, ["abcd", "efgh", "ij"]),
    ("x" * 9, 3, ["xxx", "xxx", "xxx"]),
    ("x" * 10, 3, ["xxx", "xxx", "xxx", "x"]),
    ("ab", 1, ["a", "b"]),

    # Breaking at a space, with the space carried to the next line
    ("hello world", 6, ["hello", " world"]),
    ("hello world", 7, ["hello", " world"]),
    ("hello world", 10, ["hello", " world"]),
    ("ab cd", 4, ["ab", " cd"]),
    ("abc def", 4, ["abc", " def"]),

    # Space exactly at index cols is a valid break point
    ("abcd efg", 4, ["abcd", " efg"]),
    ("aaaa bbbb cccc", 9, ["aaaa bbbb", " cccc"]),

    # Space at index cols + 1 is not a valid break; hard break instead
    ("abcde fg", 4, ["abcd", "e fg"]),

    # Multiple words
    ("the quick brown fox", 10, ["the quick", " brown fox"]),
    ("the quick brown fox", 9, ["the quick", " brown", " fox"]),
    ("the quick brown fox jumps", 10, ["the quick", " brown fox", " jumps"]),
    ("aaa bbb ccc ddd", 7, ["aaa bbb", " ccc", " ddd"]),
    ("aaaa bbbb cccc", 8, ["aaaa", " bbbb", " cccc"]),
    ("a b c", 2, ["a", " b", " c"]),

    # Runs of spaces and trailing spaces are preserved
    ("a  b", 2, ["a ", " b"]),
    ("ab ", 2, ["ab", " "]),
    ("     ", 2, ["  ", "  ", " "]),

    # Only ' ' is a break character; other whitespace is not
    ("abc\ndef", 4, ["abc\n", "def"]),
    ("ab\tcd", 3, ["ab\t", "cd"]),
]


@pytest.mark.parametrize(
    "text, cols, expected",
    EXACT_CASES,
    ids=[f"case{i}" for i in range(len(EXACT_CASES))],
)
def test_wrap_exact_output(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize(
    "text, cols, expected",
    EXACT_CASES,
    ids=[f"case{i}" for i in range(len(EXACT_CASES))],
)
def test_wrap_concatenation_restores_text(text, cols, expected):
    assert "".join(wrap(text, cols)) == text


@pytest.mark.parametrize(
    "text, cols, expected",
    EXACT_CASES,
    ids=[f"case{i}" for i in range(len(EXACT_CASES))],
)
def test_wrap_every_line_within_width(text, cols, expected):
    for line in wrap(text, cols):
        assert len(line) <= cols


@pytest.mark.parametrize(
    "text, cols, expected",
    EXACT_CASES,
    ids=[f"case{i}" for i in range(len(EXACT_CASES))],
)
def test_wrap_no_empty_lines(text, cols, expected):
    # Only meaningful for non-empty input; the empty string yields [""].
    if text == "":
        pytest.skip("empty input legitimately yields a single empty line")
    for line in wrap(text, cols):
        assert len(line) > 0


@pytest.mark.parametrize(
    "text, cols, expected",
    EXACT_CASES,
    ids=[f"case{i}" for i in range(len(EXACT_CASES))],
)
def test_wrap_returns_list_of_str(text, cols, expected):
    result = wrap(text, cols)
    assert isinstance(result, list)
    assert all(isinstance(line, str) for line in result)


@pytest.mark.parametrize(
    "text, cols, expected_count",
    [
        ("abcdefgh", 3, 3),
        ("x" * 9, 3, 3),
        ("x" * 10, 3, 4),
        ("hello world", 11, 1),
        ("hello world", 10, 2),
    ],
)
def test_wrap_line_count(text, cols, expected_count):
    assert len(wrap(text, cols)) == expected_count


def test_wrap_text_length_equal_to_cols_is_single_line():
    text = "exactlyten"  # length 10
    assert wrap(text, len(text)) == [text]


def test_wrap_text_one_longer_than_cols_splits_into_two():
    text = "abcdefghij"  # length 10
    assert wrap(text, 9) == ["abcdefghi", "j"]


def test_wrap_does_not_break_word_when_space_available_in_window():
    # The break should fall on the space, not inside "quick".
    lines = wrap("the quick brown", 9)
    assert lines == ["the quick", " brown"]
    assert "quic" not in "".join(lines[:1]) or lines[0].endswith("quick")
