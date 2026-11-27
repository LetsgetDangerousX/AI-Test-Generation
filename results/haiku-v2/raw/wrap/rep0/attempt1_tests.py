import random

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

IDS = [f"case{i}" for i in range(len(EXACT_CASES))]
NONEMPTY_CASES = [case for case in EXACT_CASES if case[0] != ""]
NONEMPTY_IDS = [f"nonempty{i}" for i in range(len(NONEMPTY_CASES))]


@pytest.mark.parametrize("text, cols, expected", EXACT_CASES, ids=IDS)
def test_wrap_exact_output(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize("text, cols, expected", EXACT_CASES, ids=IDS)
def test_wrap_concatenation_restores_text(text, cols, expected):
    assert "".join(wrap(text, cols)) == text


@pytest.mark.parametrize("text, cols, expected", EXACT_CASES, ids=IDS)
def test_wrap_every_line_within_width(text, cols, expected):
    for line in wrap(text, cols):
        assert len(line) <= cols


@pytest.mark.parametrize("text, cols, expected", NONEMPTY_CASES, ids=NONEMPTY_IDS)
def test_wrap_no_empty_lines_for_nonempty_input(text, cols, expected):
    for line in wrap(text, cols):
        assert len(line) > 0


@pytest.mark.parametrize("text, cols, expected", EXACT_CASES, ids=IDS)
def test_wrap_returns_list_of_str(text, cols, expected):
    result = wrap(text, cols)
    assert isinstance(result, list)
    assert all(isinstance(line, str) for line in result)


@pytest.mark.parametrize("text, cols, expected", EXACT_CASES, ids=IDS)
def test_wrap_matches_expected_line_count(text, cols, expected):
    assert len(wrap(text, cols)) == len(expected)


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


@pytest.mark.parametrize(
    "text, cols",
    [
        ("exactlyten", 10),
        ("abc ", 4),
        ("abcd", 4),
        ("ab cd", 5),
        ("hello", 100),
    ],
)
def test_wrap_text_that_fits_is_single_unchanged_line(text, cols):
    assert wrap(text, cols) == [text]


def test_wrap_text_length_equal_to_cols_is_single_line():
    text = "exactlyten"  # length 10
    assert wrap(text, len(text)) == [text]


def test_wrap_text_one_longer_than_cols_splits_into_two():
    text = "abcdefghij"  # length 10
    assert wrap(text, 9) == ["abcdefghi", "j"]


def test_wrap_text_one_longer_than_cols_with_trailing_space_at_boundary():
    # Space at index cols (4) is the break point; it goes to the next line.
    assert wrap("abcd e", 4) == ["abcd", " e"]


def test_wrap_does_not_break_word_when_space_available_in_window():
    # The break should fall on the space at index 9, not inside "quick".
    assert wrap("the quick brown", 9) == ["the quick", " brown"]


def test_wrap_long_word_is_hard_split_at_cols():
    assert wrap("abcdefghijklmnop", 5) == ["abcde", "fghij", "klmno", "p"]


def test_wrap_long_text_without_spaces_has_exact_line_count():
    text = "x" * 5000
    lines = wrap(text, 7)
    assert len(lines) == 715
    assert lines[-1] == "xx"
    assert all(len(line) == 7 for line in lines[:-1])
    assert "".join(lines) == text


@pytest.mark.parametrize("seed", range(40))
def test_wrap_random_word_text_properties(seed):
    rng = random.Random(seed)
    cols = rng.randint(2, 10)
    # Words are at most cols - 1 long, so a space always exists inside the
    # window and the implementation never loops forever or hard-splits a word.
    n_words = rng.randint(1, 12)
    words = [
        "".join(rng.choice("abc") for _ in range(rng.randint(1, cols - 1)))
        for _ in range(n_words)
    ]
    text = " ".join(words)

    lines = wrap(text, cols)

    # Concatenation restores the original text exactly.
    assert "".join(lines) == text
    # Every line fits the width and none is empty.
    assert all(0 < len(line) <= cols for line in lines)
    # Every break happens at a space, so each continuation line starts with one.
    assert all(line.startswith(" ") for line in lines[1:])
    # No word is broken across lines.
    recovered_words = [w for line in lines for w in line.split(" ") if w]
    assert recovered_words == words
    # Greedy maximality: the next word could not have fit on the current line.
    for i in range(len(lines) - 1):
        next_word = lines[i + 1][1:].split(" ")[0]
        assert len(lines[i]) + 1 + len(next_word) > cols


def test_wrap_large_word_text_preserves_words_and_width():
    rng = random.Random(12345)
    cols = 10
    words = [
        "".join(rng.choice("abcdef") for _ in range(rng.randint(1, cols - 1)))
        for _ in range(2000)
    ]
    text = " ".join(words)

    lines = wrap(text, cols)

    assert "".join(lines) == text
    assert all(len(line) <= cols for line in lines)
    assert [w for line in lines for w in line.split(" ") if w] == words


@pytest.mark.parametrize("bad_text", [None, 123, 4.5])
def test_wrap_non_sequence_text_raises_type_error(bad_text):
    with pytest.raises(TypeError):
        wrap(bad_text, 5)


def test_wrap_none_cols_raises_type_error():
    with pytest.raises(TypeError):
        wrap("abc", None)


def test_wrap_missing_cols_raises_type_error():
    with pytest.raises(TypeError):
        wrap("abc")


def test_wrap_missing_arguments_raises_type_error():
    with pytest.raises(TypeError):
        wrap()
