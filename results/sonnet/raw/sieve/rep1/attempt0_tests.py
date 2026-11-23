import pytest
from sieve import sieve


def ref_primes(n):
    out = []
    for k in range(2, n + 1):
        if k > 1 and all(k % d for d in range(2, int(k ** 0.5) + 1)):
            out.append(k)
    return out


@pytest.mark.parametrize("n,expected", [
    (0, []),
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
    (20, [2, 3, 5, 7, 11, 13, 17, 19]),
    (25, [2, 3, 5, 7, 11, 13, 17, 19, 23]),
    (30, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]),
])
def test_known_values(n, expected):
    assert sieve(n) == expected


def test_negative_returns_empty():
    assert sieve(-5) == []


def test_inclusive_upper_bound_prime():
    assert sieve(97)[-1] == 97
    assert sieve(96)[-1] == 89


def test_prime_squares_excluded():
    r = sieve(130)
    for p in (4, 9, 25, 49, 121):
        assert p not in r


def test_count_100():
    r = sieve(100)
    assert len(r) == 25
    assert r[-1] == 97


def test_count_1000():
    r = sieve(1000)
    assert len(r) == 168
    assert r == ref_primes(1000)


@pytest.mark.parametrize("n", [2, 8, 15, 49, 50, 121, 169, 200, 289])
def test_matches_reference(n):
    assert sieve(n) == ref_primes(n)


def test_sorted_unique():
    r = sieve(500)
    assert r == sorted(set(r))


def test_returns_list():
    assert isinstance(sieve(10), list)


def test_independent_calls():
    assert sieve(10) == sieve(10)
    assert sieve(5) == [2, 3, 5]


def test_prefix_property():
    assert sieve(100)[:len(sieve(50))] == sieve(50)


def test_non_int_raises():
    with pytest.raises(TypeError):
        sieve("10")
    with pytest.raises(TypeError):
        sieve(None)
