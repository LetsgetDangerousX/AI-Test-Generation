import random

import pytest

from longest_common_subsequence import longest_common_subsequence


def _is_subsequence(sub, s):
    it = iter(s)
    return all(ch in it for ch in sub)


def _reference_lcs_length(a, b):
    prev = [0] * (len(b) + 1)
    for ca in a:
        cur = [0] * (len(b) + 1)
        for j, cb in enumerate(b, 1):
            if ca == cb:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(prev[j], cur[j - 1])
        prev = cur
    return prev[-1]


# --- Examples with a unique longest common subsequence: exact match ---

@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("abc", "abc", "abc"),
        ("a", "a", "a"),
        ("abcde", "ace", "ace"),
        ("aaaa", "aa", "aa"),
        ("xabcx", "abc", "abc"),
        ("abcdef", "acf", "acf"),
        ("hello", "help", "hel"),
        ("AbC", "abc", "b"),
        ("abc", "xyz", ""),
        ("a", "b", ""),
    ],
)
def test_unique_lcs_exact_value(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# --- Empty-string edge cases ---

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
def test_empty_input_returns_empty_string(a, b):
    assert longest_common_subsequence(a, b) == ""


# --- Tie cases: any valid answer is accepted, so check validity and length ---

@pytest.mark.parametrize(
    "a, b, expected_len",
    [
        ("headache", "pentadactyl", 5),
        ("ab", "ba", 1),
        ("abc", "cba", 1),
        ("abcdef", "fedcba", 1),
        ("ABCBDAB", "BDCABA", 4),
        ("AGGTAB", "GXTXAYB", 4),
    ],
)
def test_tied_cases_return_valid_maximal_subsequence(a, b, expected_len):
    result = longest_common_subsequence(a, b)
    assert isinstance(result, str)
    assert len(result) == expected_len
    assert _is_subsequence(result, a)
    assert _is_subsequence(result, b)
    assert len(result) == _reference_lcs_length(a, b)


def test_spec_example_headache_pentadactyl_is_valid_and_maximal():
    a, b = "headache", "pentadactyl"
    result = longest_common_subsequence(a, b)
    assert len(result) == 5
    assert _is_subsequence(result, a)
    assert _is_subsequence(result, b)


# --- Structural properties ---

@pytest.mark.parametrize("s", ["a", "abc", "headache", "mississippi", "xyzzy"])
def test_identical_strings_return_themselves(s):
    assert longest_common_subsequence(s, s) == s


@pytest.mark.parametrize("s", ["abc", "headache", "xyz"])
def test_result_with_empty_string_is_empty_both_orders(s):
    assert longest_common_subsequence(s, "") == ""
    assert longest_common_subsequence("", s) == ""


@pytest.mark.parametrize(
    "a, b",
    [
        ("abc", "abcdef"),
        ("abcdef", "abc"),
        ("headache", "pentadactyl"),
        ("pentadactyl", "headache"),
        ("xyzabc", "abc"),
        ("AGGTAB", "GXTXAYB"),
    ],
)
def test_length_is_symmetric(a, b):
    assert len(longest_common_subsequence(a, b)) == len(
        longest_common_subsequence(b, a)
    )


@pytest.mark.parametrize(
    "a, b",
    [
        ("abc", "abcdef"),
        ("headache", "pentadactyl"),
        ("abcdefgh", "hgfedcba"),
    ],
)
def test_result_length_bounded_by_shorter_input(a, b):
    result = longest_common_subsequence(a, b)
    assert len(result) <= min(len(a), len(b))


def test_prefix_is_fully_returned():
    assert longest_common_subsequence("abc", "abcdef") == "abc"


def test_suffix_is_fully_returned():
    assert longest_common_subsequence("xyzabc", "abc") == "abc"


def test_case_sensitivity_is_respected():
    assert longest_common_subsequence("ABC", "abc") == ""


def test_result_is_not_just_first_argument_when_it_should_differ():
    # Only 'b' is common; a faulty version returning `a` would fail.
    assert longest_common_subsequence("ab", "bz") == "b"


def test_result_is_not_just_second_argument_when_it_should_differ():
    # Only 'b' is common; a faulty version returning `b` would fail.
    assert longest_common_subsequence("zb", "b") == "b"


# --- Boundary: long inputs (kept linear-recursion to stay fast) ---

def test_long_identical_strings_do_not_exceed_recursion_limit():
    s = "a" * 300
    assert longest_common_subsequence(s, s) == s


def test_long_prefix_relationship_is_linear_and_exact():
    a = "ab" * 100
    b = a + "xyz"
    assert longest_common_subsequence(a, b) == a


# --- Deterministic pseudo-random cross-check against reference DP ---

def test_matches_reference_length_on_seeded_random_strings():
    rng = random.Random(12345)
    alphabet = "abc"
    for _ in range(60):
        la = rng.randint(0, 7)
        lb = rng.randint(0, 7)
        a = "".join(rng.choice(alphabet) for _ in range(la))
        b = "".join(rng.choice(alphabet) for _ in range(lb))
        result = longest_common_subsequence(a, b)
        assert isinstance(result, str)
        assert _is_subsequence(result, a), (a, b, result)
        assert _is_subsequence(result, b), (a, b, result)
        assert len(result) == _reference_lcs_length(a, b), (a, b, result)
