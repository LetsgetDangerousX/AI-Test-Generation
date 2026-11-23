import pytest
from sieve import sieve


def naive_primes(n):
    return [k for k in range(2, n + 1) if all(k % d for d in range(2, int(k ** 0.5) + 1))]


@pytest.mark.parametrize("n,expected", [
    (1, []),
    (2, [2]),
    (3, [2, 3]),
    (4, [2, 3]),
    (5, [2, 3, 5]),
    (6, [2, 3, 5]),
    (7, [2, 3, 5, 7]),
    (9, [2, 3, 5, 7]),
    (10, [2, 3, 5, 7]),
    (11, [2, 3, 5, 7, 11]),
    (12, [2, 3, 5, 7, 11]),
    (13, [2, 3, 5, 7, 11, 13]),
    (25, [2, 3, 5, 7, 11, 13, 17, 19, 23]),
    (30, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]),
])
def test_known_values(n, expected):
    assert sieve(n) == expected


def test_zero_and_negative_empty():
    assert sieve(0) == []
    assert sieve(-5) == []


def test_one_is_empty():
    assert sieve(1) == []


def test_max_prime_included():
    assert sieve(97)[-1] == 97
    assert sieve(29)[-1] == 29


def test_max_composite_excluded():
    assert sieve(100)[-1] == 97
    assert sieve(49)[-1] == 47


def test_prime_squares_excluded():
    result = sieve(130)
    for p in (4, 9, 25, 49, 121):
        assert p not in result


def test_count_100():
    assert len(sieve(100)) == 25


def test_count_1000():
    r = sieve(1000)
    assert len(r) == 168
    assert r[-1] == 997


def test_matches_naive():
    assert sieve(500) == naive_primes(500)


def test_sorted_unique():
    r = sieve(200)
    assert r == sorted(set(r))


def test_returns_list():
    assert isinstance(sieve(10), list)


def test_independent_calls():
    assert sieve(10) == sieve(10)
    assert sieve(5) == [2, 3, 5]
