import math
import pytest

from gcd import gcd


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (35, 21, 7),
        (21, 35, 7),
        (12, 18, 6),
        (18, 12, 6),
        (17, 5, 1),
        (5, 17, 1),
        (100, 10, 10),
        (10, 100, 10),
        (48, 36, 12),
        (54, 24, 6),
        (270, 192, 6),
        (1071, 462, 21),
        (462, 1071, 21),
        (13, 13, 13),
        (1, 1, 1),
        (1, 99, 1),
        (99, 1, 1),
    ],
)
def test_gcd_known_values(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize("n", [0, 1, 2, 7, 100, 12345])
def test_gcd_with_zero_second(n):
    assert gcd(n, 0) == n


@pytest.mark.parametrize("n", [1, 2, 7, 100, 12345])
def test_gcd_with_zero_first(n):
    assert gcd(0, n) == n


def test_gcd_both_zero():
    assert gcd(0, 0) == 0


@pytest.mark.parametrize("a, b", [(8, 12), (9, 28), (0, 5), (7, 0), (1000, 75), (3, 3)])
def test_gcd_commutative(a, b):
    assert gcd(a, b) == gcd(b, a)


@pytest.mark.parametrize("a, b", [(8, 12), (9, 28), (1000, 75), (91, 49), (360, 84)])
def test_gcd_matches_math(a, b):
    assert gcd(a, b) == math.gcd(a, b)


def test_gcd_exhaustive_small():
    for a in range(0, 40):
        for b in range(0, 40):
            assert gcd(a, b) == math.gcd(a, b)


@pytest.mark.parametrize("a, b", [(2, 4), (3, 9), (6, 36), (5, 25)])
def test_gcd_one_divides_other(a, b):
    assert gcd(a, b) == a
    assert gcd(b, a) == a


def test_gcd_consecutive_fibonacci():
    assert gcd(832040, 514229) == 1
    assert gcd(514229, 832040) == 1


def test_gcd_large_numbers():
    assert gcd(2**40, 2**30) == 2**30
    assert gcd(10**18, 10**9) == 10**9
    assert gcd(2**61 - 1, 2**31 - 1) == 1


def test_gcd_scaled():
    for k in (2, 3, 10, 97):
        assert gcd(k * 12, k * 18) == k * 6


def test_gcd_returns_int():
    assert isinstance(gcd(35, 21), int)
