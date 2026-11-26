import random

import pytest

from wrap import wrap


ALPHABET = "abcdefghijklmnopqrstuvwxyz"


# --- Exact expected outputs -------------------------------------------------

@pytest.mark.parametrize(
    "text, cols, expected",
    [
        # empty and trivial inputs
        ("", 1, [""]),
        ("a", 1, ["a"]),
        ("abc", 3, ["abc"]),
        ("abc", 10, ["abc"]),
        # no spaces: hard breaks at exactly cols
        ("abcdef", 5, ["abcde", "f"]),
        ("abcdefghij", 3, ["abc", "def", "ghi", "j"]),
        ("abcdefghijklmnop", 5, ["abcde", "fghij", "klmno", "p"]),
        # simple word breaks
        ("hello world", 6, ["hello", " world"]),
        ("hello world foo", 7, ["hello", " world", " foo"]),
        ("ab cd ef", 3, ["ab", " cd", " ef"]),
        ("aaa bbb ccc ddd", 7, ["aaa bbb", " ccc", " ddd"]),
        # boundary: space exactly at index cols is a valid break
        ("abc de", 3, ["abc", " de"]),
        ("abcd e", 4, ["abcd", " e"]),
        ("abcd efg", 4, ["abcd", " efg"]),
        # boundary: space at index cols+1 is NOT a valid break
        ("abcdef g", 5, ["abcde", "f g"]),
        # long word followed by spaced text
        ("abcdefgh ij", 4, ["abcd", "efgh", " ij"]),
        # spaces preserved, including runs and trailing spaces
        ("ab  cd", 3, ["ab ", " cd"]),
        ("ab   ", 2, ["ab", "  ", " "]),
        ("  ab", 3, [" ", " ab"]),
        (" ab cd", 3, [" ab", " cd"]),
        # longer multi-line paragraph
        (
            "the quick brown fox jumps over the lazy dog",
            10,
            ["the quick", " brown fox", " jumps", " over the", " lazy dog"],
        ),
    ],
)
def test_exact_wrap_output(text, cols, expected):
    assert wrap(text, cols) == expected


# --- Hard-break behaviour on text without spaces -----------------------------

@pytest.mark.parametrize(
    "n, cols",
    [(1, 1), (2, 1), (5, 2), (6, 2), (7, 3), (9, 3), (10, 3), (26, 7), (26, 26), (26, 1)],
)
def test_no_spaces_hard_wraps_into_chunks(n, cols):
    s = ALPHABET[:n]
    expected = [s[i:i + cols] for i in range(0, n, cols)]
    assert wrap(s, cols) == expected


# --- Boundary: text length relative to cols ----------------------------------

@pytest.mark.parametrize("cols", [1, 2, 3, 5, 10, 100])
def test_text_exactly_cols_long_is_single_line(cols):
    s = ALPHABET[:cols]
    assert wrap(s, cols) == [s]


@pytest.mark.parametrize("cols", [1, 2, 3, 5, 10])
def test_text_one_over_cols_splits_into_two(cols):
    s = ALPHABET[:cols + 1]
    assert wrap(s, cols) == [s[:cols], s[cols:]]


def test_text_much_shorter_than_cols_unchanged():
    assert wrap("tiny", 1000) == ["tiny"]


def test_large_cols_does_not_alter_spaced_text():
    s = "one two three"
    assert wrap(s, 10**6) == [s]


# --- Return type and independence --------------------------------------------

def test_returns_list_of_strings():
    result = wrap("hello world foo", 7)
    assert isinstance(result, list)
    assert all(isinstance(line, str) for line in result)


def test_each_call_returns_fresh_list():
    first = wrap("ab cd ef", 3)
    first.append("garbage")
    second = wrap("ab cd ef", 3)
    assert second == ["ab", " cd", " ef"]


# --- Error conditions --------------------------------------------------------

def test_none_text_raises_type_error():
    with pytest.raises(TypeError):
        wrap(None, 5)


def test_non_string_text_raises_type_error():
    with pytest.raises(TypeError):
        wrap(12345, 3)


def test_none_cols_raises_type_error():
    with pytest.raises(TypeError):
        wrap("abc", None)


def test_string_cols_raises_type_error():
    with pytest.raises(TypeError):
        wrap("abc", "3")


# --- Property-based checks with a fixed seed ---------------------------------

def _random_single_spaced_text(rng, cols):
    """Words of length 1..cols-1 joined by single spaces.

    Keeping words shorter than cols guarantees every break lands on a space.
    """
    word_count = rng.randint(1, 30)
    words = []
    for _ in range(word_count):
        length = rng.randint(1, cols - 1)
        words.append("".join(rng.choice("abcxyz") for _ in range(length)))
    return " ".join(words)


@pytest.mark.parametrize("seed", range(20))
@pytest.mark.parametrize("cols", [2, 3, 4, 5, 7, 10, 15])
def test_random_single_spaced_text_properties(seed, cols):
    rng = random.Random(seed * 1000 + cols)
    text = _random_single_spaced_text(rng, cols)
    lines = wrap(text, cols)

    # Concatenation restores the original text exactly.
    assert "".join(lines) == text

    # Every line respects the column width.
    assert all(len(line) <= cols for line in lines)

    # No empty lines are produced for well-formed input.
    assert all(line for line in lines)

    # Greedy property: a continuation line starts with the separating space,
    # and the next word would not have fit on the previous line.
    for i in range(len(lines) - 1):
        nxt = lines[i + 1]
        assert nxt.startswith(" ")
        next_word = nxt[1:].split(" ")[0]
        assert len(lines[i]) + 1 + len(next_word) > cols
