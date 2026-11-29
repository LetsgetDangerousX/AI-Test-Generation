import random

import pytest

from wrap import wrap


# ---------------------------------------------------------------------------
# Exact expected outputs. Every case here terminates on the implementation.
#
# Note: wrap() loops forever when the remaining text starts with a space,
# is longer than cols, and has no other space in positions 1..cols. For
# example, wrap("hello world", 5), wrap("lorem ipsum dolor sit", 9), and
# wrap("abc def", 2) hang. No input in this file reaches that state.
# ---------------------------------------------------------------------------

EXACT_CASES = [
    # empty and single-character inputs
    ("", 1, [""]),
    ("a", 1, ["a"]),
    ("ab", 1, ["a", "b"]),
    # no spaces: hard break at exactly cols characters
    ("abcdef", 2, ["ab", "cd", "ef"]),
    ("abcdefg", 3, ["abc", "def", "g"]),
    ("abcd", 3, ["abc", "d"]),
    ("abcdefghij", 3, ["abc", "def", "ghi", "j"]),
    ("aaaa", 4, ["aaaa"]),
    ("abcdefghi", 3, ["abc", "def", "ghi"]),
    # single spaces, boundary positions
    ("a b", 3, ["a b"]),
    ("a b c", 3, ["a b", " c"]),
    ("a b c", 2, ["a", " b", " c"]),
    ("ab cd ef", 5, ["ab cd", " ef"]),
    ("ab cdx ef", 5, ["ab", " cdx", " ef"]),
    ("hello world", 6, ["hello", " world"]),
    ("hello world", 10, ["hello", " world"]),
    ("hello world", 11, ["hello world"]),
    ("hello world foo", 6, ["hello", " world", " foo"]),
    ("abc def", 4, ["abc", " def"]),
    ("abc def", 6, ["abc", " def"]),
    ("abcd efg", 4, ["abcd", " efg"]),
    ("ab cdef", 5, ["ab", " cdef"]),
    ("abc de fg", 4, ["abc", " de", " fg"]),
    ("a b c d e f", 3, ["a b", " c", " d", " e", " f"]),
    ("lorem ipsum dolor", 9, ["lorem", " ipsum", " dolor"]),
    ("the quick brown fox", 10, ["the quick", " brown fox"]),
    ("the quick brown fox", 9, ["the quick", " brown", " fox"]),
    # a word longer than cols at the start of the text is hard-broken
    ("abcdefgh ij", 4, ["abcd", "efgh", " ij"]),
    ("abcde fgh", 4, ["abcd", "e", " fgh"]),
    ("abcdef gh", 5, ["abcde", "f gh"]),
    # runs of spaces are preserved, including trailing spaces
    ("a  b", 2, ["a ", " b"]),
    ("ab  cd", 3, ["ab ", " cd"]),
    ("ab ", 2, ["ab", " "]),
    ("abc ", 3, ["abc", " "]),
    ("ab   ", 2, ["ab", "  ", " "]),
    ("ab cd ", 3, ["ab", " cd", " "]),
    # leading spaces are preserved
    ("  a", 2, [" ", " a"]),
    # only the space character is a break point
    ("a\tb", 2, ["a\t", "b"]),
]


@pytest.mark.parametrize("text, cols, expected", EXACT_CASES)
def test_exact_output(text, cols, expected):
    assert wrap(text, cols) == expected


# ---------------------------------------------------------------------------
# Result type and shape
# ---------------------------------------------------------------------------

def test_returns_list():
    assert isinstance(wrap("hello world", 6), list)


def test_every_element_is_str():
    result = wrap("the quick brown fox jumps", 7)
    assert all(isinstance(line, str) for line in result)


def test_empty_text_gives_single_empty_string():
    assert wrap("", 10) == [""]


def test_empty_text_with_cols_one():
    assert wrap("", 1) == [""]


@pytest.mark.parametrize("text, cols", [("", 1), ("a", 1), ("ab", 1), ("  ", 1)])
def test_result_is_never_empty_list(text, cols):
    assert len(wrap(text, cols)) >= 1


# ---------------------------------------------------------------------------
# Text that already fits is returned unchanged as one line
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text", ["a", "abc", "hello world", "a b c", "  x  "])
def test_text_at_or_below_cols_is_single_line(text):
    assert wrap(text, len(text)) == [text]
    assert wrap(text, len(text) + 1) == [text]
    assert wrap(text, len(text) + 50) == [text]


@pytest.mark.parametrize("text", ["hello world", "abcdef", "a b c d"])
def test_one_less_than_length_splits(text):
    result = wrap(text, len(text) - 1)
    assert len(result) == 2
    assert "".join(result) == text


# ---------------------------------------------------------------------------
# Invariants: concatenation restores text, each line fits
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, cols, _expected", EXACT_CASES)
def test_join_restores_original_text(text, cols, _expected):
    assert "".join(wrap(text, cols)) == text


@pytest.mark.parametrize("text, cols, _expected", EXACT_CASES)
def test_each_line_within_cols(text, cols, _expected):
    for line in wrap(text, cols):
        assert len(line) <= cols


@pytest.mark.parametrize("text, cols, _expected", EXACT_CASES)
def test_no_empty_lines_for_nonempty_text(text, cols, _expected):
    if text:
        assert all(line for line in wrap(text, cols))


@pytest.mark.parametrize("text, cols, expected", EXACT_CASES)
def test_line_count_matches_expected(text, cols, expected):
    assert len(wrap(text, cols)) == len(expected)


# ---------------------------------------------------------------------------
# Word-boundary behaviour
# ---------------------------------------------------------------------------

def test_break_happens_at_last_space_that_fits():
    assert wrap("alpha beta gamma", 10) == ["alpha beta", " gamma"]


def test_word_is_not_split_when_it_fits_on_next_line():
    lines = wrap("aa bbbb", 5)
    assert lines == ["aa", " bbbb"]
    assert "bbbb" in lines[1]


def test_space_exactly_at_cols_boundary_is_used():
    # space sits at index 5 == cols, so it is a valid break point
    assert wrap("ab cd ef", 5) == ["ab cd", " ef"]


def test_space_at_index_cols_on_longer_text():
    # space at index 4 == cols; line length equals cols exactly
    assert wrap("abcd efg", 4) == ["abcd", " efg"]


def test_space_just_past_cols_is_not_used():
    # space at index 6 > cols=5, so a hard break at 5 is used
    assert wrap("abcdef gh", 5) == ["abcde", "f gh"]


def test_space_one_past_cols_is_not_used_mid_text():
    # space at index 5 > cols=4 is ignored; hard break at 4
    assert wrap("abcde fgh", 4) == ["abcd", "e", " fgh"]


def test_break_prefers_later_space_over_earlier():
    assert wrap("a b c d e f", 3) == ["a b", " c", " d", " e", " f"]


@pytest.mark.parametrize(
    "text, cols, expected",
    [
        ("abcdefgh", 3, ["abc", "def", "gh"]),
        ("abcdefgh ij", 4, ["abcd", "efgh", " ij"]),
        ("abcdefghi", 3, ["abc", "def", "ghi"]),
    ],
)
def test_overlong_word_is_hard_broken(text, cols, expected):
    assert wrap(text, cols) == expected


def test_hard_broken_lines_are_exactly_cols_long():
    lines = wrap("abcdefghijkl", 4)
    assert lines == ["abcd", "efgh", "ijkl"]
    assert all(len(line) == 4 for line in lines)


# ---------------------------------------------------------------------------
# Space preservation
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "text, cols",
    [
        ("a  b", 2),
        ("ab   ", 2),
        ("  a", 2),
        ("a    b    c", 5),
        ("x  y  z  w", 4),
        ("ab  cd", 3),
    ],
)
def test_total_space_count_preserved(text, cols):
    lines = wrap(text, cols)
    assert "".join(lines).count(" ") == text.count(" ")


def test_leading_spaces_not_trimmed():
    lines = wrap("  a", 2)
    assert lines[0].startswith(" ")
    assert lines[0] == " "


def test_trailing_spaces_not_trimmed():
    lines = wrap("ab   ", 2)
    assert "".join(lines) == "ab   "
    assert lines[-1] == " "


def test_multiple_spaces_between_words_preserved():
    assert wrap("a  b", 2) == ["a ", " b"]


def test_double_space_break_keeps_both_spaces_across_lines():
    assert wrap("ab  cd", 3) == ["ab ", " cd"]


# ---------------------------------------------------------------------------
# Boundary values for cols
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("cols", [1, 2, 3])
def test_very_small_cols_no_spaces(cols):
    text = "abcdefghi"
    lines = wrap(text, cols)
    assert all(len(line) <= cols for line in lines)
    assert "".join(lines) == text


def test_cols_one_on_plain_text():
    assert wrap("abc", 1) == ["a", "b", "c"]


def test_cols_equal_length_gives_one_line():
    text = "hello world"
    assert wrap(text, len(text)) == [text]


def test_cols_one_less_than_length_on_spaced_text():
    assert wrap("hello world", 10) == ["hello", " world"]


def test_large_cols_gives_one_line():
    text = "the quick brown fox"
    assert wrap(text, 10_000) == [text]


# ---------------------------------------------------------------------------
# Determinism
# ---------------------------------------------------------------------------

def test_repeated_calls_are_identical():
    text = "the quick brown fox"
    first = wrap(text, 9)
    assert first == ["the quick", " brown", " fox"]
    for _ in range(5):
        assert wrap(text, 9) == first


# ---------------------------------------------------------------------------
# Seeded randomized property checks
# ---------------------------------------------------------------------------

ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def _random_single_space_case(rng):
    # words have length <= cols-1, so a single space always lies inside the
    # window and the wrap never gets stuck on a leading space
    cols = rng.randint(2, 12)
    word_count = rng.randint(1, 15)
    words = []
    for _ in range(word_count):
        length = rng.randint(1, cols - 1)
        words.append("".join(rng.choice(ALPHABET) for _ in range(length)))
    return cols, words


def test_seeded_random_single_space_properties():
    rng = random.Random(12345)
    for case_index in range(300):
        cols, words = _random_single_space_case(rng)
        text = " ".join(words)
        lines = wrap(text, cols)

        assert "".join(lines) == text, f"case {case_index}: join mismatch"

        for line in lines:
            assert 0 < len(line) <= cols, f"case {case_index}: bad line {line!r}"

        recovered = [tok for line in lines for tok in line.split(" ") if tok]
        assert recovered == words, f"case {case_index}: words altered"

        # Greedy fill: the next word would not have fit on the current line.
        for i in range(len(lines) - 1):
            next_word = [tok for tok in lines[i + 1].split(" ") if tok][0]
            assert len(lines[i]) + 1 + len(next_word) > cols, (
                f"case {case_index}: line {i} was not greedily filled"
            )


def _random_double_space_case(rng):
    # words have length <= cols-3 and separators are 1 or 2 spaces, which
    # guarantees a usable space always lies inside the window
    cols = rng.randint(4, 12)
    word_count = rng.randint(1, 12)
    words = []
    seps = []
    for _ in range(word_count):
        length = rng.randint(1, cols - 3)
        words.append("".join(rng.choice(ALPHABET) for _ in range(length)))
    for _ in range(word_count - 1):
        seps.append(" " * rng.randint(1, 2))
    text = words[0]
    for sep, word in zip(seps, words[1:]):
        text += sep + word
    return cols, words, text


def test_seeded_random_multi_space_properties():
    rng = random.Random(777)
    for case_index in range(300):
        cols, words, text = _random_double_space_case(rng)
        lines = wrap(text, cols)

        assert "".join(lines) == text, f"case {case_index}: join mismatch"

        for line in lines:
            assert 0 < len(line) <= cols, f"case {case_index}: bad line {line!r}"

        assert "".join(lines).count(" ") == text.count(" "), (
            f"case {case_index}: space count changed"
        )

        recovered = [tok for line in lines for tok in line.split(" ") if tok]
        assert recovered == words, f"case {case_index}: words altered"
