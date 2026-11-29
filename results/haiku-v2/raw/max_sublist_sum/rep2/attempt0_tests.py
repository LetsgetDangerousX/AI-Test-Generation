import itertools
import random

import pytest

from max_sublist_sum import max_sublist_sum


def brute_force_max_sublist_sum(arr):
    """Reference: max over all contiguous sublists, including the empty one (sum 0)."""
    best = 0
    n = len(arr)
    for i in range(n + 1):
        for j in range(i, n + 1):
            s = sum(arr[i:j])
            if s > best:
                best = s
    return best


# ---------- Spec example ----------

def test_spec_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


# ---------- Empty and trivial inputs ----------

def test_empty_list_returns_zero():
    assert max_sublist_sum([]) == 0


@pytest.mark.parametrize("value", [1, 7, 1000000, 0])
def test_single_nonnegative_element(value):
    assert max_sublist_sum([value]) == value


@pytest.mark.parametrize("value", [-1, -7, -1000000])
def test_single_negative_element_returns_zero(value):
    # Empty sublist (sum 0) is allowed, so a single negative yields 0.
    assert max_sublist_sum([value]) == 0


def test_single_zero():
    assert max_sublist_sum([0]) == 0


# ---------- Uniform sign inputs ----------

def test_all_positive_returns_total_sum():
    assert max_sublist_sum([1, 2, 3, 4, 5]) == 15


def test_all_positive_with_large_values():
    assert max_sublist_sum([1000, 2000, 3000]) == 6000


@pytest.mark.parametrize(
    "arr",
    [
        [-1, -2],
        [-5, -3, -8],
        [-100, -1, -50, -2],
    ],
)
def test_all_negative_returns_zero(arr):
    assert max_sublist_sum(arr) == 0


def test_all_zeros_returns_zero():
    assert max_sublist_sum([0, 0, 0, 0]) == 0


def test_zeros_mixed_with_positive():
    assert max_sublist_sum([0, 3, 0, 4, 0]) == 7


# ---------- Mixed-sign known cases ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),   # classic Kadane example
        ([1, 2, 3], 6),
        ([-1, -2, -3, 10, -20], 10),           # best is a lone late positive
        ([5, -100, 5], 5),                     # do not bridge a huge negative
        ([3, -1, -1, 3], 4),                   # bridge small negatives
        ([-5, 10, -5], 10),
        ([1, -1, 1, -1, 1], 1),
        ([-10, 3, 4, -1, -10, 7], 7),          # single element beats earlier run
        ([9, -10, 8], 9),                      # first run beats later run
        ([8, -10, 9], 9),                      # later run beats first run
        ([5, -5, 5], 5),                       # run reset to zero must not lose the 5
        ([5, -5, 5, -1], 5),
        ([-3, 5], 5),                          # recover after negative prefix
        ([-3, -1, 4], 4),
        ([2, -1], 2),                          # prefix is best
        ([1, -2, 3], 3),                       # suffix is best
        ([0, -1, 0, 2, -1], 2),
    ],
)
def test_known_mixed_cases(arr, expected):
    assert max_sublist_sum(arr) == expected


# ---------- Boundary and numeric edge cases ----------

def test_large_integers_do_not_overflow_semantics():
    assert max_sublist_sum([10**18, -1, 10**18]) == 1999999999999999999


def test_large_negative_between_positives_is_cut():
    assert max_sublist_sum([10**12, -10**13, 10**12]) == 10**12


def test_alternating_pattern_long_input():
    arr = [1, -1] * 50000
    assert max_sublist_sum(arr) == 1


def test_long_all_positive_input():
    arr = [1] * 100000
    assert max_sublist_sum(arr) == 100000


def test_long_input_with_single_peak():
    arr = [-1] * 50000 + [7] + [-1] * 50000
    assert max_sublist_sum(arr) == 7


# ---------- Input handling ----------

def test_does_not_mutate_input():
    arr = [4, -5, 2, 1, -1, 3]
    snapshot = list(arr)
    max_sublist_sum(arr)
    assert arr == snapshot


def test_returns_int_type():
    result = max_sublist_sum([1, -2, 3])
    assert isinstance(result, int)
    assert result == 3


def test_accepts_tuple_input():
    assert max_sublist_sum((1, -2, 3)) == 3


def test_repeated_calls_are_independent():
    arr = [2, -1, 2]
    first = max_sublist_sum(arr)
    second = max_sublist_sum(arr)
    assert first == second == 3


# ---------- Error conditions ----------

def test_none_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(None)


def test_integer_argument_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(5)


def test_string_elements_raise_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(["a", "b"])


# ---------- Exhaustive small-input equivalence with brute force ----------

def test_exhaustive_small_lists_match_brute_force():
    values = [-2, -1, 0, 1, 2]
    for n in range(0, 5):
        for arr in itertools.product(values, repeat=n):
            arr = list(arr)
            expected = brute_force_max_sublist_sum(arr)
            assert max_sublist_sum(arr) == expected, f"mismatch on {arr}"


# ---------- Seeded randomized equivalence with brute force ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 42, 1234, 99991])
def test_seeded_random_matches_brute_force(seed):
    rng = random.Random(seed)
    for _ in range(50):
        n = rng.randint(0, 15)
        arr = [rng.randint(-10, 10) for _ in range(n)]
        expected = brute_force_max_sublist_sum(arr)
        assert max_sublist_sum(arr) == expected, f"seed={seed} arr={arr}"
