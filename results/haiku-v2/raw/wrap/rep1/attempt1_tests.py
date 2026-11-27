import random

import pytest

from wrap import wrap


# Inputs that make wrap() loop forever are deliberately excluded. The loop never
# shrinks the text when the remainder starts with a space and no other space
# lies in text[:cols + 1]. Examples: wrap("hello world", 5), wrap("a b cdefgh", 5),
# wrap("abcd efgh", 4), wrap("a b", 1), wrap("a bc", 2). Also excluded: cols == 0
# and negative cols, which never terminate.


# Each case: (text, cols, expected lines). Expected values were derived by hand
# from the algorithm: break at the last space within text[:cols+1], otherwise
# hard-break at cols; the break space stays at the start of the next line.
WRAP_CASES = [
    # Empty and short input
    ("", 5, [""]),
    ("a", 1, ["a"]),
    ("abc", 3, ["abc"]),
    ("abc", 100, ["abc"]),
    ("abcd", 4, ["abcd"]),
    # Hard breaks (no spaces)
    ("abcd", 3, ["abc", "d"]),
    ("abcde", 4, ["abcd", "e"]),
    ("abcdefg", 3, ["abc", "def", "g"]),
    ("abcdefgh", 3, ["abc", "def", "gh"]),
    ("abcdefghij", 4, ["abcd", "efgh", "ij"]),
    ("abc", 1, ["a", "b", "c"]),
    ("supercalifragilistic is", 8, ["supercal", "ifragili", "stic is"]),
    # Space at index cols or inside the window
    ("ab cd", 3, ["ab", " cd"]),
    ("abc d", 3, ["abc", " d"]),
    ("abc de", 3, ["abc", " de"]),
    ("abcd ef", 4, ["abcd", " ef"]),
    ("abcd e", 4, ["abcd", " e"]),
    ("ab cde", 4, ["ab", " cde"]),
    ("abcd efg", 4, ["abcd", " efg"]),
    ("abc def", 4, ["abc", " def"]),
    # Space just outside the window must not be used
    ("abcde fg", 4, ["abcd", "e fg"]),
    # Breaks at the last space that fits
    ("hello world", 6, ["hello", " world"]),
    ("hello world", 7, ["hello", " world"]),
    ("hello world foo", 11, ["hello world", " foo"]),
    ("hello world foo bar", 11, ["hello world", " foo bar"]),
    ("aaa bbb ccc", 7, ["aaa bbb", " ccc"]),
    ("a b c", 4, ["a b", " c"]),
    ("a b c d e", 5, ["a b c", " d e"]),
    ("ab cd ef", 5, ["ab cd", " ef"]),
    ("ab cdef gh", 6, ["ab", " cdef", " gh"]),
    ("the quick brown fox jumps", 10, ["the quick", " brown fox", " jumps"]),
    ("aa bb cc dd ee", 5, ["aa bb", " cc", " dd", " ee"]),
    # Runs of spaces are preserved
    ("a  b", 2, ["a ", " b"]),
    ("ab  cd", 4, ["ab ", " cd"]),
    ("abc   ", 3, ["abc", "   "]),
    ("abc  ", 4, ["abc ", " "]),
    ("     ", 2, ["  ", "  ", " "]),
    # Leading spaces are preserved
    ("  ab", 4, ["  ab"]),
    ("  ab", 3, [" ", " ab"]),
    # Non-ASCII characters
    ("\u00e9\u00e9\u00e9", 2, ["\u00e9\u00e9", "\u00e9"]),
    ("\u00e9 \u00fc", 2, ["\u00e9", " \u00fc"]),
]


@pytest.mark.parametrize(
    "text, cols, expected",
    WRAP_CASES,
    ids=[f"case{i}" for i in range(len(WRAP_CASES))],
)
def test_wrap_exact_output(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize(
    "text, cols, expected",
    WRAP_CASES,
    ids=[f"case{i}" for i in range(len(WRAP_CASES))],
)
def test_wrap_returns_list_of_str(text, cols, expected):
    result = wrap(text, cols)
    assert isinstance(result, list)
    assert all(isinstance(line, str) for line in result)


@pytest.mark.parametrize(
    "text, cols, expected",
    WRAP_CASES,
    ids=[f"case{i}" for i in range(len(WRAP_CASES))],
)
def test_wrap_concatenation_restores_original(text, cols, expected):
    assert "".join(wrap(text, cols)) == text


@pytest.mark.parametrize(
    "text, cols, expected",
    WRAP_CASES,
    ids=[f"case{i}" for i in range(len(WRAP_CASES))],
)
def test_wrap_no_line_exceeds_cols(text, cols, expected):
    for line in wrap(text, cols):
        assert len(line) <= cols


@pytest.mark.parametrize(
    "text, cols, expected",
    [case for case in WRAP_CASES if case[0]],
    ids=[f"case{i}" for i, case in enumerate(WRAP_CASES) if case[0]],
)
def test_wrap_no_empty_lines_for_nonempty_text(text, cols, expected):
    assert all(len(line) > 0 for line in wrap(text, cols))


@pytest.mark.parametrize("cols", [1, 2, 3, 4, 5, 10])
def test_wrap_text_shorter_or_equal_to_cols_is_single_line(cols):
    text = "a" * cols
    assert wrap(text, cols) == [text]


@pytest.mark.parametrize("length", [2, 3, 5, 8])
def test_wrap_text_one_longer_than_cols_splits_into_two(length):
    text = "x" * (length + 1)
    assert wrap(text, length) == ["x" * length, "x"]


def test_wrap_long_word_without_spaces_is_hard_broken_exactly():
    text = "a" * 25
    assert wrap(text, 10) == ["a" * 10, "a" * 10, "a" * 5]


def test_wrap_prefers_last_space_within_window():
    # Spaces at indices 1 and 3 both fit in the window; the later one must be chosen.
    assert wrap("a b c", 4) == ["a b", " c"]


def test_wrap_prefers_last_space_within_window_multi_step():
    # Each step must choose the last space inside its own window.
    assert wrap("ab cd ef", 5) == ["ab cd", " ef"]


def test_wrap_does_not_break_at_space_beyond_cols():
    # The space at index 5 is outside the window of width 4, so the word is hard-broken.
    assert wrap("abcdef g", 4) == ["abcd", "ef g"]


def test_wrap_break_space_moves_to_next_line_start():
    result = wrap("abc def", 4)
    assert result == ["abc", " def"]
    assert result[1].startswith(" ")


def test_wrap_trailing_spaces_are_kept_at_end():
    result = wrap("abc  ", 4)
    assert result == ["abc ", " "]
    assert "".join(result) == "abc  "


@pytest.mark.parametrize(
    "seed, cols",
    [(1, 2), (2, 3), (3, 4), (4, 5), (5, 7), (6, 10)],
)
def test_wrap_deterministic_words_invariants(seed, cols):
    # Words are at most cols - 1 long and separated by 1 to 3 spaces. This
    # guarantees the algorithm always terminates. A fixed seed keeps it deterministic.
    rng = random.Random(seed)
    pieces = []
    for _ in range(40):
        word_len = rng.randint(1, cols - 1)
        pieces.append("".join(rng.choice("abcxyz") for _ in range(word_len)))
        pieces.append(" " * rng.randint(1, 3))
    text = "".join(pieces[:-1])

    result = wrap(text, cols)

    assert "".join(result) == text
    assert all(len(line) <= cols for line in result)
    assert len(result) >= 1


@pytest.mark.parametrize("cols", [2, 3, 4, 6])
def test_wrap_hard_break_only_text_has_exact_chunks(cols):
    text = "q" * (cols * 3 + 1)
    expected = ["q" * cols] * 3 + ["q"]
    assert wrap(text, cols) == expected


def test_wrap_none_text_raises_type_error():
    with pytest.raises(TypeError):
        wrap(None, 3)


def test_wrap_non_sized_text_raises_type_error():
    with pytest.raises(TypeError):
        wrap(123, 3)


def test_wrap_string_cols_raises_type_error():
    with pytest.raises(TypeError):
        wrap("abc", "3")
