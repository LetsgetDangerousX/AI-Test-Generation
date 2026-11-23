import pytest
from sieve import sieve


def test_max_zero_empty():
    assert sieve(0) == []


def test_max_one_empty():
    assert sieve(1) == []


def test_max_two():
    assert sieve(2) == [2]


def test_max_three():
    assert sieve(3) == [2, 3]


def test_max_four_excludes_composite():
    assert sieve(4) == [2, 3]


def test_max_five():
    assert sieve(5) == [2, 3, 5]


def test_inclusive_upper_bound_prime():
    assert sieve(13) == [2, 3, 5, 7, 11, 13]


def test_upper_bound_composite():
    assert sieve(14) == [2, 3, 5, 7, 11, 13]


def test_up_to_10():
    assert sieve(10) == [2, 3, 5, 7]


def test_up_to_30():
    assert sieve(30) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_up_to_100():
    assert sieve(100) == [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
        53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
    ]


@pytest.mark.parametrize("n", [4, 6, 8, 9, 15, 25, 49, 121, 169])
def test_composites_excluded(n):
    assert n not in sieve(n + 1)


@pytest.mark.parametrize("n", [2, 3, 5, 7, 11, 97, 101, 997])
def test_primes_included_at_bound(n):
    r = sieve(n)
    assert r[-1] == n


def test_count_1000():
    r = sieve(1000)
    assert len(r) == 168
    assert r[-1] == 997


def test_count_2000():
    assert len(sieve(2000)) == 303


def test_sorted_unique():
    r = sieve(200)
    assert r == sorted(set(r))


def test_returns_list():
    assert isinstance(sieve(10), list)


def test_negative_empty():
    assert sieve(-5) == []


def test_independent_calls():
    assert sieve(10) == sieve(10)
    assert sieve(7) == [2, 3, 5, 7]
