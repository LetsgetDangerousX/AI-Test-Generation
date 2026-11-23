import pytest

from wrap import wrap


@pytest.mark.parametrize(
    "text,cols,expected",
    [
        ("", 5, [""]),
        ("abc", 3, ["abc"]),
        ("abc", 10, ["abc"]),
        ("ab cd", 5, ["ab cd"]),
        ("a", 1, ["a"]),
    ],
)
def test_short_text_single_line(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize(
    "text,cols,expected",
    [
        ("abcdef", 3, ["abc", "def"]),
        ("abcdefgh", 3, ["abc", "def", "gh"]),
        ("abcdef", 2, ["ab", "cd", "ef"]),
        ("abc", 1, ["a", "b", "c"]),
    ],
)
def test_no_spaces_hard_break(text, cols, expected):
    assert wrap(text, cols) == expected


def test_break_at_space_keeps_space_on_next_line():
    assert wrap("hello world", 8) == ["hello", " world"]


def test_space_exactly_at_index_cols():
    assert wrap("abc def", 4) == ["abc", " def"]


def test_last_space_within_limit_chosen():
    assert wrap("ab cd ef", 5) == ["ab cd", " ef"]


def test_quick_brown_fox():
    assert wrap("the quick brown fox", 10) == ["the quick", " brown fox"]


def test_multiple_lines_word_boundaries():
    assert wrap("one two three four", 9) == ["one two", " three", " four"]


def test_long_word_split_then_space_break():
    assert wrap("aaaaaaa bb", 4) == ["aaaa", "aaa", " bb"]


def test_multiple_spaces_preserved():
    assert wrap("a  b", 3) == ["a ", " b"]


@pytest.mark.parametrize(
    "text,cols",
    [
        ("", 3),
        ("abcdefgh", 3),
        ("abc def", 4),
        ("the quick brown fox", 10),
        ("one two three four", 9),
        ("aaaaaaa bb", 4),
        ("a  b", 3),
        ("abc", 1),
    ],
)
def test_invariants(text, cols):
    lines = wrap(text, cols)
    assert "".join(lines) == text
    assert all(len(l) <= cols for l in lines)
