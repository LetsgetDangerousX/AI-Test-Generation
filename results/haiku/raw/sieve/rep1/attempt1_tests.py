import math

import pytest

from sieve import sieve


def _is_prime(n):
    """Independent reference primality test using trial division."""
    if n < 2:
        return False
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            return False
    return True


def _reference_primes(limit):
    return [n for n in range(2, limit + 1) if _is_prime(n)]


@pytest.mark.parametrize(
    "limit, expected",
    [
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
def test_small_known_values(limit, expected):
    assert sieve(limit) == expected


def test_max_100_exact_list():
    expected = [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
        67, 71, 73, 79, 83, 89, 97,
    ]
    assert sieve(100) == expected


def test_max_50_exact_list():
    expected = [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
    ]
    assert sieve(50) == expected


@pytest.mark.parametrize("prime", [2, 3, 5, 7, 11, 13, 97, 101, 997])
def test_upper_bound_is_inclusive_when_prime(prime):
    result = sieve(prime)
    assert result[-1] == prime
    assert prime in result


@pytest.mark.parametrize("prime", [3, 5, 7, 11, 13, 97, 101])
def test_prime_just_above_limit_is_excluded(prime):
    result = sieve(prime - 1)
    assert prime not in result
    assert all(p < prime for p in result)


@pytest.mark.parametrize("limit", [0, -1, -2, -100])
def test_non_positive_limits_return_empty_list(limit):
    assert sieve(limit) == []


def test_returns_list_instance():
    assert isinstance(sieve(10), list)


def test_returns_list_for_empty_range():
    result = sieve(1)
    assert isinstance(result, list)
    assert result == []


def test_elements_are_plain_ints():
    result = sieve(100)
    assert all(type(p) is int for p in result)


@pytest.mark.parametrize("square", [4, 9, 25, 49, 121, 169, 289])
def test_squares_of_primes_are_excluded(square):
    result = sieve(square)
    assert square not in result
    assert result == _reference_primes(square)


@pytest.mark.parametrize("carmichael", [561, 1105, 1729])
def test_carmichael_numbers_are_excluded(carmichael):
    # Fermat-style pseudoprimes must not slip through.
    result = sieve(carmichael)
    assert carmichael not in result
    assert result == _reference_primes(carmichael)


def test_twin_prime_pairs_up_to_100():
    result = set(sieve(100))
    twins = [(p, p + 2) for p in sorted(result) if p + 2 in result]
    assert twins == [
        (3, 5), (5, 7), (11, 13), (17, 19), (29, 31), (41, 43),
        (59, 61), (71, 73),
    ]


def test_consecutive_prime_gaps_up_to_50():
    result = sieve(50)
    gaps = [b - a for a, b in zip(result, result[1:])]
    assert gaps == [1, 2, 2, 4, 2, 4, 2, 4, 6, 2, 6, 4, 2, 4]


def test_prefix_property_across_limits():
    # sieve(n) must equal the primes <= n taken from any larger sieve.
    big = sieve(400)
    for n in range(0, 401, 7):
        assert sieve(n) == [p for p in big if p <= n]


def test_pi_1000_count_and_last_prime():
    result = sieve(1000)
    assert len(result) == 168
    assert result[-1] == 997


def test_pi_2000_count_and_last_prime():
    result = sieve(2000)
    assert len(result) == 303
    assert result[-1] == 1999


def test_pi_10000_count_and_last_prime():
    result = sieve(10000)
    assert len(result) == 1229
    assert result[-1] == 9973


def test_only_even_prime_is_two():
    result = sieve(1000)
    assert [p for p in result if p % 2 == 0] == [2]


def test_result_is_strictly_increasing():
    result = sieve(500)
    assert all(a < b for a, b in zip(result, result[1:]))


def test_no_duplicates():
    result = sieve(500)
    assert len(result) == len(set(result))


def test_all_elements_are_prime():
    result = sieve(500)
    assert all(_is_prime(p) for p in result)


def test_no_composite_numbers_included():
    limit = 500
    result = set(sieve(limit))
    composites = [n for n in range(4, limit + 1) if not _is_prime(n)]
    assert not any(c in result for c in composites)


def test_no_primes_missing():
    limit = 500
    result = set(sieve(limit))
    missing = [n for n in range(2, limit + 1) if _is_prime(n) and n not in result]
    assert missing == []


@pytest.mark.parametrize("limit", list(range(0, 301)))
def test_matches_reference_for_every_limit_up_to_300(limit):
    assert sieve(limit) == _reference_primes(limit)


def test_repeated_calls_give_same_result():
    first = sieve(200)
    second = sieve(200)
    assert first == second


def test_results_are_independent_lists():
    first = sieve(50)
    first.append(999)
    assert sieve(50) == _reference_primes(50)


@pytest.mark.parametrize("bad_input", [2.5, 10.0, "10", None, [10], (10,)])
def test_non_integer_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        sieve(bad_input)


@pytest.mark.parametrize("bad_input", [1j, b"10"])
def test_other_non_numeric_inputs_raise_type_error(bad_input):
    with pytest.raises(TypeError):
        sieve(bad_input)
