import math
import pytest

from gcd import gcd


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (35, 21, 7),
        (21, 35, 7),
        (12, 18, 6),
        (18, 12, 6),
        (17, 13, 1),
        (13, 17, 1),
        (100, 10, 10),
        (10, 100, 10),
        (48, 36, 12),
        (270, 192, 6),
        (1, 1, 1),
        (7, 7, 7),
        (1, 999, 1),
        (999, 1, 1),
        (2, 4, 2),
        (9, 6, 3),
        (8, 12, 4),
        (1071, 462, 21),
        (462, 1071, 21),
    ],
)
def test_gcd_values(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize("a", [0, 1, 5, 42, 1000])
def test_gcd_zero_second(a):
    assert gcd(a, 0) == a


@pytest.mark.parametrize("b", [1, 5, 42, 1000])
def test_gcd_zero_first(b):
    assert gcd(0, b) == b


def test_gcd_both_zero():
    assert gcd(0, 0) == 0


@pytest.mark.parametrize("a,b", [(35, 21), (12, 18), (17, 5), (0, 9), (100, 75)])
def test_gcd_commutative(a, b):
    assert gcd(a, b) == gcd(b, a)


@pytest.mark.parametrize("a,b", [(35, 21), (12, 18), (17, 5), (0, 9), (100, 75), (270, 192)])
def test_gcd_matches_math(a, b):
    assert gcd(a, b) == math.gcd(a, b)


def test_gcd_multiples():
    assert gcd(6 * 7, 6 * 11) == 6
    assert gcd(5 * 13, 5) == 5


def test_gcd_large_values():
    assert gcd(2**40, 2**20) == 2**20
    assert gcd(10**12, 10**9) == 10**9


def test_gcd_consecutive_fibonacci():
    assert gcd(832040, 514229) == 1


def test_gcd_coprime_large():
    assert gcd(2**31 - 1, 2**30) == 1


def test_gcd_returns_int():
    assert isinstance(gcd(12, 18), int)


def test_gcd_exhaustive_small():
    for a in range(0, 25):
        for b in range(0, 25):
            assert gcd(a, b) == math.gcd(a, b)
