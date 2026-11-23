import pytest

from wrap import wrap


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("", 5, [""]),
        ("hello", 5, ["hello"]),
        ("hello", 10, ["hello"]),
        ("abc def", 100, ["abc def"]),
        ("a", 1, ["a"]),
        ("abc", 1, ["a", "b", "c"]),
        ("abcdef", 5, ["abcde", "f"]),
        ("abcdefghij", 3, ["abc", "def", "ghi", "j"]),
        ("abcdefghi", 3, ["abc", "def", "ghi"]),
        ("hello world", 8, ["hello", " world"]),
        ("aa bb cc", 5, ["aa bb", " cc"]),
        ("aa bb cc", 4, ["aa", " bb", " cc"]),
        ("abcde fgh", 5, ["abcde", " fgh"]),
        ("ab  cd", 3, ["ab ", " cd"]),
        ("abcd efgh ijkl", 9, ["abcd efgh", " ijkl"]),
    ],
)
def test_wrap_exact(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize(
    "text, cols",
    [
        ("hello world", 8),
        ("aa bb cc", 5),
        ("aa bb cc", 4),
        ("ab  cd", 3),
        ("abcd efgh ijkl", 9),
        ("abcdefghij", 3),
        ("abcde fgh", 5),
    ],
)
def test_wrap_properties(text, cols):
    lines = wrap(text, cols)
    assert "".join(lines) == text
    assert all(len(line) <= cols for line in lines)


def test_exact_width_not_split():
    assert wrap("ab cd", 5) == ["ab cd"]


def test_one_over_width_splits_at_space():
    assert wrap("ab cd", 4) == ["ab", " cd"]


def test_returns_list():
    assert isinstance(wrap("abc", 2), list)
