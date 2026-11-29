import random

import pytest

from longest_common_subsequence import longest_common_subsequence


def is_subsequence(sub, s):
    """Return True if `sub` can be obtained from `s` by deleting characters."""
    it = iter(s)
    return all(ch in it for ch in sub)


def reference_lcs_length(a, b):
    """Standard O(n*m) dynamic-programming LCS length, used as an oracle."""
    prev = [0] * (len(b) + 1)
    for ca in a:
        curr = [0] * (len(b) + 1)
        for j, cb in enumerate(b, start=1):
            if ca == cb:
                curr[j] = prev[j - 1] + 1
            else:
                curr[j] = max(prev[j], curr[j - 1])
        prev = curr
    return prev[-1]


def random_pairs(seed, count, max_len, alphabet):
    rng = random.Random(seed)
    pairs = []
    for _ in range(count):
        a = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, max_len)))
        b = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, max_len)))
        pairs.append((a, b))
    return pairs


# ---------------------------------------------------------------- basics

def test_returns_str_type():
    result = longest_common_subsequence("abc", "abd")
    assert isinstance(result, str)
    assert result == "ab"


def test_spec_example():
    assert longest_common_subsequence("headache", "pentadactyl") == "eadac"


# ------------------------------------------------- exact, unique-answer cases

@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("abc", "abc", "abc"),
        ("a", "a", "a"),
        ("hello", "hello", "hello"),
        ("abcde", "ace", "ace"),
        ("ace", "abcde", "ace"),
        ("xabcx", "abc", "abc"),
        ("abc", "xaybzc", "abc"),
        ("abc", "abcdef", "abc"),
        ("def", "abcdef", "def"),
        ("abcdef", "bcd", "bcd"),
        ("aaa", "aa", "aa"),
        ("aaaa", "aa", "aa"),
        ("aaaaaaaa", "aaa", "aaa"),
        ("aXbY", "ab", "ab"),
        ("Abc", "abc", "bc"),
        ("a1b2", "12", "12"),
        ("héllo", "hél", "hél"),
        ("ab", "a", "a"),
        ("ba", "a", "a"),
        ("abcabc", "cab", "cab"),
        ("a b", "a  b", "a b"),
        ("a b c", "abc", "abc"),
    ],
)
def test_exact_unique_answer(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# ------------------------------------------------------------- no overlap

@pytest.mark.parametrize(
    "a, b",
    [
        ("abc", "def"),
        ("a", "b"),
        ("abc", "ABC"),
        ("ab", "c"),
        ("xyz", "uvw"),
        ("0", "1"),
    ],
)
def test_no_common_characters_gives_empty(a, b):
    assert longest_common_subsequence(a, b) == ""


# ------------------------------------------------------------ empty inputs

@pytest.mark.parametrize(
    "a, b",
    [
        ("", ""),
        ("", "abc"),
        ("abc", ""),
        ("", "a"),
        ("a", ""),
    ],
)
def test_empty_input_returns_empty(a, b):
    assert longest_common_subsequence(a, b) == ""


# ------------------------------------------- ties: any longest answer is OK

@pytest.mark.parametrize(
    "a, b, allowed",
    [
        ("ab", "ba", {"a", "b"}),
        ("abc", "cba", {"a", "b", "c"}),
        ("abcdefgh", "hgfedcba", {"a", "b", "c", "d", "e", "f", "g", "h"}),
        ("日本語", "語本", {"日", "本", "語"}),
    ],
)
def test_tie_returns_one_of_the_longest(a, b, allowed):
    result = longest_common_subsequence(a, b)
    assert len(result) == 1
    assert result in allowed


# -------------------------------- longest length known, answer may vary

@pytest.mark.parametrize(
    "a, b, expected_len",
    [
        ("ABCBDAB", "BDCABA", 4),
        ("AGGTAB", "GXTXAYB", 4),
        ("abcdgh", "aedfhr", 3),
        ("abcxyz", "xyzabc", 3),
        ("ab" * 5, "ba" * 5, 9),
    ],
)
def test_longest_length_and_validity(a, b, expected_len):
    result = longest_common_subsequence(a, b)
    assert len(result) == expected_len
    assert is_subsequence(result, a)
    assert is_subsequence(result, b)


# ----------------------------------------------------- identity / symmetry

@pytest.mark.parametrize("s", ["a", "abc", "banana", "mississippi", "0123456789"])
def test_identical_strings_return_themselves(s):
    assert longest_common_subsequence(s, s) == s


@pytest.mark.parametrize(
    "a, b",
    [
        ("headache", "pentadactyl"),
        ("ABCBDAB", "BDCABA"),
        ("abcde", "ace"),
        ("xabcx", "abc"),
        ("", "abc"),
    ],
)
def test_length_is_symmetric(a, b):
    assert len(longest_common_subsequence(a, b)) == len(
        longest_common_subsequence(b, a)
    )


# ------------------------------------------- properties on seeded random data

@pytest.mark.parametrize(
    "a, b",
    random_pairs(seed=20240601, count=60, max_len=7, alphabet="abc"),
)
def test_random_pairs_match_reference_length(a, b):
    result = longest_common_subsequence(a, b)
    assert len(result) == reference_lcs_length(a, b)


@pytest.mark.parametrize(
    "a, b",
    random_pairs(seed=987654, count=60, max_len=7, alphabet="abcd"),
)
def test_random_pairs_result_is_common_subsequence(a, b):
    result = longest_common_subsequence(a, b)
    assert is_subsequence(result, a)
    assert is_subsequence(result, b)


@pytest.mark.parametrize(
    "a, b",
    random_pairs(seed=55, count=40, max_len=8, alphabet="ab"),
)
def test_result_not_longer_than_shorter_input(a, b):
    result = longest_common_subsequence(a, b)
    assert len(result) <= min(len(a), len(b))


# ---------------------------------------------------- boundary / ordering

def test_order_is_preserved_not_reversed():
    # "ab" is a common subsequence; "ba" would be wrong because it is not
    # a subsequence of "abx" in the required order.
    assert longest_common_subsequence("abx", "axb") == "ab"


def test_single_char_longer_string_matches_at_end():
    assert longest_common_subsequence("zzzzzq", "q") == "q"


def test_single_char_longer_string_matches_at_start():
    assert longest_common_subsequence("q", "qzzzzz") == "q"
