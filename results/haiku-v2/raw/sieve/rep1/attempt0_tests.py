import math
import random

import pytest

from sieve import sieve


def reference_is_prime(n):
    if n < 2:
        return False
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            return False
    return True


def reference_primes(limit):
    return [n for n in range(0, limit + 1) if reference_is_prime(n)]


# --- Small known outputs -------------------------------------------------

@pytest.mark.parametrize(
    "limit, expected",
    [
        (0, []),
        (1, []),
        (2, [2]),
        (3, [2, 3]),
        (4, [2, 3]),
        (5, [2, 3, 5]),
        (6, [2, 3, 5]),
        (7, [2, 3, 5, 7]),
        (8, [2, 3, 5, 7]),
        (9, [2, 3, 5, 7]),
        (10, [2, 3, 5, 7]),
        (11, [2, 3, 5, 7, 11]),
        (12, [2, 3, 5, 7, 11]),
        (13, [2, 3, 5, 7, 11, 13]),
        (20, [2, 3, 5, 7, 11, 13, 17, 19]),
        (30, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]),
    ],
)
def test_known_small_outputs(limit, expected):
    assert sieve(limit) == expected


# --- Boundary and inclusivity --------------------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 97, 101, 997])
def test_upper_bound_is_inclusive_when_prime(p):
    result = sieve(p)
    assert result[-1] == p


@pytest.mark.parametrize("c", [4, 6, 8, 9, 10, 12, 100, 1000])
def test_upper_bound_excluded_when_composite(c):
    result = sieve(c)
    assert c not in result
    assert all(x < c for x in result)
    assert result == [x for x in reference_primes(c) if x <= c]


def test_bound_one_below_prime_excludes_prime():
    assert sieve(6) == [2, 3, 5]
    assert 7 not in sieve(6)
    assert sieve(7)[-1] == 7


@pytest.mark.parametrize("sq", [4, 9, 25, 49, 121])
def test_prime_squares_are_excluded(sq):
    assert sq not in sieve(sq)
    assert sq not in sieve(sq + 10)


def test_carmichael_number_excluded():
    # 561 = 3 * 11 * 17 is a Carmichael number, composite.
    assert 561 not in sieve(561)
    assert 561 not in sieve(1000)


# --- Non-positive inputs -------------------------------------------------

@pytest.mark.parametrize("limit", [0, -1, -10, -1000])
def test_non_positive_limit_returns_empty(limit):
    assert sieve(limit) == []


# --- Known prime counts (pi(n)) ------------------------------------------

@pytest.mark.parametrize(
    "limit, count",
    [(10, 4), (100, 25), (1000, 168), (10000, 1229)],
)
def test_prime_counting_function(limit, count):
    assert len(sieve(limit)) == count


def test_largest_prime_below_10000():
    assert sieve(10000)[-1] == 9973


def test_first_and_last_of_100():
    result = sieve(100)
    assert result[0] == 2
    assert result[-1] == 97


# --- Matches an independent reference ------------------------------------

@pytest.mark.parametrize("limit", [50, 100, 250, 300])
def test_matches_reference_exactly(limit):
    assert sieve(limit) == reference_primes(limit)[1:] if reference_primes(limit)[0] == 0 else True
    assert sieve(limit) == [n for n in range(2, limit + 1) if reference_is_prime(n)]


def test_matches_reference_for_every_limit_up_to_200():
    for limit in range(0, 201):
        expected = [n for n in range(2, limit + 1) if reference_is_prime(n)]
        assert sieve(limit) == expected, f"mismatch at limit={limit}"


def test_matches_reference_for_1000():
    expected = [n for n in range(2, 1001) if reference_is_prime(n)]
    assert sieve(1000) == expected


def test_seeded_random_limits_match_reference():
    rng = random.Random(12345)
    for _ in range(25):
        limit = rng.randint(0, 600)
        expected = [n for n in range(2, limit + 1) if reference_is_prime(n)]
        assert sieve(limit) == expected, f"mismatch at limit={limit}"


# --- Output properties ---------------------------------------------------

def test_all_results_are_prime_and_unique_and_sorted():
    result = sieve(2000)
    assert all(reference_is_prime(x) for x in result)
    assert len(result) == len(set(result))
    assert result == sorted(result)


def test_all_results_are_ints_not_bools():
    result = sieve(50)
    assert all(type(x) is int for x in result)


def test_result_is_list():
    result = sieve(20)
    assert isinstance(result, list)
    assert not isinstance(result, tuple)


def test_consecutive_primes_are_gap_consistent():
    # Every integer in [2, 100] that is not in the result must have a
    # prime factor <= its square root, i.e. be composite.
    result = set(sieve(100))
    for n in range(2, 101):
        if n in result:
            assert reference_is_prime(n)
        else:
            assert not reference_is_prime(n)


def test_repeated_calls_are_deterministic():
    assert sieve(500) == sieve(500)


def test_returned_list_is_independent_per_call():
    first = sieve(30)
    first.append(999)
    second = sieve(30)
    assert second == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_result_grows_monotonically_with_limit():
    previous = []
    for limit in range(0, 60):
        current = sieve(limit)
        assert current[: len(previous)] == previous
        previous = current


# --- Argument handling ---------------------------------------------------

def test_keyword_argument_max():
    assert sieve(max=10) == [2, 3, 5, 7]


# --- Error conditions ----------------------------------------------------

@pytest.mark.parametrize("bad", [10.0, 10.5, "10", None, [10]])
def test_non_integer_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        sieve(bad)
