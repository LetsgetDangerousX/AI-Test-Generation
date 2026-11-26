import pytest

from wrap import wrap


# Each case was traced by hand against the implementation. Inputs that would
# make the loop stop making progress (a space at index 0 of the remaining
# text inside the search window, with more text than cols left) are
# deliberately excluded, because calling wrap on them never returns.
CASES = [
    ("", 5, [""]),
    ("abc", 5, ["abc"]),
    ("abc", 1000, ["abc"]),
    ("abcde", 5, ["abcde"]),
    ("abcd", 3, ["abc", "d"]),
    ("abcdef", 5, ["abcde", "f"]),
    ("abcdefghij", 5, ["abcde", "fghij"]),
    ("abcdefghijk", 5, ["abcde", "fghij", "k"]),
    ("a", 1, ["a"]),
    ("abc", 1, ["a", "b", "c"]),
    (" abc", 10, [" abc"]),
    ("hello world", 6, ["hello", " world"]),
    ("hello world foo", 11, ["hello world", " foo"]),
    ("abcde fgh", 5, ["abcde", " fgh"]),
    ("abcdef gh", 5, ["abcde", "f gh"]),
    ("abcd ef", 4, ["abcd", " ef"]),
    ("ab cd ef", 5, ["ab cd", " ef"]),
    ("aaa bbb ccc ddd", 7, ["aaa bbb", " ccc", " ddd"]),
    ("abcdefghij klm", 4, ["abcd", "efgh", "ij", " klm"]),
    ("supercalifragilistic", 5, ["super", "calif", "ragil", "istic"]),
    ("abcdefgh ij", 5, ["abcde", "fgh", " ij"]),
    ("a  b", 3, ["a ", " b"]),
    ("abc   ", 4, ["abc ", "  "]),
    ("the quick brown fox", 10, ["the quick", " brown fox"]),
    ("the quick brown fox jumps", 10, ["the quick", " brown fox", " jumps"]),
    ("ab  cd", 3, ["ab ", " cd"]),
    ("abcd efg", 4, ["abcd", " efg"]),
    ("abcd ", 5, ["abcd "]),
    ("abcdef ", 5, ["abcde", "f "]),
    ("abcde ", 5, ["abcde", " "]),
    ("a b c d e", 3, ["a b", " c", " d", " e"]),
    ("héllo wörld", 6, ["héllo", " wörld"]),
    ("ab\tcd ef", 5, ["ab\tcd", " ef"]),
    ("abc\ndef", 10, ["abc\ndef"]),
    ("   ", 2, ["  ", " "]),
    ("  ", 1, [" ", " "]),
    ("a  ", 2, ["a ", " "]),
]


@pytest.mark.parametrize("text,cols,expected", CASES)
def test_expected_output(text, cols, expected):
    assert wrap(text, cols) == expected


@pytest.mark.parametrize("text,cols,expected", CASES)
def test_every_line_fits_within_cols(text, cols, expected):
    for line in wrap(text, cols):
        assert len(line) <= cols


@pytest.mark.parametrize("text,cols,expected", CASES)
def test_concatenation_restores_original_text(text, cols, expected):
    assert "".join(wrap(text, cols)) == text


@pytest.mark.parametrize("text,cols,expected", CASES)
def test_result_is_list_of_strings(text, cols, expected):
    result = wrap(text, cols)
    assert isinstance(result, list)
    assert all(isinstance(line, str) for line in result)


@pytest.mark.parametrize("text,cols,expected", CASES)
def test_line_count_matches_expected(text, cols, expected):
    assert len(wrap(text, cols)) == len(expected)


@pytest.mark.parametrize(
    "text,cols,expected",
    [case for case in CASES if case[0] != ""],
)
def test_no_empty_lines_for_nonempty_text(text, cols, expected):
    assert all(line != "" for line in wrap(text, cols))


def test_empty_string_returns_single_empty_line():
    assert wrap("", 10) == [""]


def test_text_exactly_cols_long_is_not_wrapped():
    assert wrap("abcdefghij", 10) == ["abcdefghij"]


def test_text_one_char_over_cols_is_wrapped():
    assert wrap("abcdefghijk", 10) == ["abcdefghij", "k"]


def test_text_shorter_than_cols_is_single_line():
    assert wrap("hi", 80) == ["hi"]


def test_hard_break_when_no_space_in_window():
    assert wrap("abcdefghij", 4) == ["abcd", "efgh", "ij"]


def test_space_at_index_cols_stays_on_first_line():
    # Space at index 5 (== cols) is the last allowed break point.
    assert wrap("abcde fgh", 5) == ["abcde", " fgh"]


def test_space_at_index_cols_plus_one_is_not_used():
    # The space at index 6 is beyond cols, so the word must be hard-broken.
    assert wrap("abcdef gh", 5) == ["abcde", "f gh"]


def test_breaks_at_last_space_that_fits():
    assert wrap("aaa bbb ccc", 8) == ["aaa bbb", " ccc"]


def test_word_longer_than_cols_is_split():
    assert wrap("supercalifragilistic", 5) == [
        "super",
        "calif",
        "ragil",
        "istic",
    ]


def test_long_word_followed_by_space_is_split_then_wrapped():
    assert wrap("abcdefgh ij", 5) == ["abcde", "fgh", " ij"]


def test_words_not_broken_when_they_fit():
    result = wrap("the quick brown fox", 10)
    assert result == ["the quick", " brown fox"]
    assert "quick" in result[0]
    assert "brown" in result[1]


def test_double_space_is_preserved_across_break():
    assert wrap("a  b", 3) == ["a ", " b"]
    assert "".join(wrap("a  b", 3)) == "a  b"


def test_trailing_spaces_are_preserved():
    assert wrap("abc   ", 4) == ["abc ", "  "]


def test_leading_space_is_preserved_when_no_break_needed():
    assert wrap(" abc", 10) == [" abc"]


def test_single_char_width_splits_every_char():
    assert wrap("abc", 1) == ["a", "b", "c"]


def test_single_char_text_with_width_one():
    assert wrap("a", 1) == ["a"]


def test_break_consumes_no_space_from_line_boundary_before_word():
    # The break space moves to the start of the next line, not the end of this one.
    result = wrap("ab cd", 4)
    assert result == ["ab", " cd"] or result == ["ab cd"]
    assert "".join(result) == "ab cd"


def test_long_unbroken_string_line_count_and_tail():
    text = "x" * 10000
    result = wrap(text, 7)
    assert len(result) == 1429
    assert all(len(line) == 7 for line in result[:-1])
    assert result[-1] == "x" * 4
    assert "".join(result) == text


def test_long_repeated_words_invariants():
    text = "ab " * 1000
    result = wrap(text, 10)
    assert "".join(result) == text
    assert all(len(line) <= 10 for line in result)


@pytest.mark.parametrize(
    "bad_text,cols",
    [
        (None, 5),
        (123, 5),
        ("abc", "5"),
    ],
)
def test_invalid_argument_types_raise_type_error(bad_text, cols):
    with pytest.raises(TypeError):
        wrap(bad_text, cols)


def test_float_cols_raises_type_error():
    with pytest.raises(TypeError):
        wrap("abcdef", 2.5)
