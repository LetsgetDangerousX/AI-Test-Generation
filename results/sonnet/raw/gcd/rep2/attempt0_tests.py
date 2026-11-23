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
        (1071, 462, 21),
        (462, 1071, 21),
        (7, 7, 7),
        (1, 1, 1),
        (1, 99, 1),
        (99, 1, 1),
        (2, 4, 2),
        (4, 2, 2),
        (9, 6, 3),
        (6, 9, 3),
        (8, 12, 4),
        (24, 36, 12),
        (14, 49, 7),
    ],
)
def test_gcd_known_values(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize("a", [0, 1, 2, 5, 17, 100, 12345])
def test_zero_second_argument(a):
    assert gcd(a, 0) == a


@pytest.mark.parametrize("b", [1, 2, 5, 17, 100, 12345])
def test_zero_first_argument(b):
    assert gcd(0, b) == b


def test_both_zero():
    assert gcd(0, 0) == 0


@pytest.mark.parametrize("a,b", [(3, 5), (8, 13), (21, 34), (89, 144), (1000003, 999983)])
def test_coprime(a, b):
    assert gcd(a, b) == 1
    assert gcd(b, a) == 1


@pytest.mark.parametrize("a,b", [(12, 18), (35, 21), (0, 5), (7, 0), (100, 75), (81, 54)])
def test_commutative(a, b):
    assert gcd(a, b) == gcd(b, a)


@pytest.mark.parametrize("k", [1, 2, 3, 7, 10, 25])
def test_scaling(k):
    assert gcd(k * 12, k * 18) == k * 6


@pytest.mark.parametrize("a,b", [(a, b) for a in range(0, 25) for b in range(0, 25)])
def test_matches_math_gcd(a, b):
    assert gcd(a, b) == math.gcd(a, b)


def test_large_values():
    assert gcd(2**64, 2**40) == 2**40
    assert gcd(2**61 - 1, 2**31 - 1) == 1
    assert gcd(10**18, 10**9) == 10**9


def test_multiple_relationship():
    assert gcd(5, 25) == 5
    assert gcd(25, 5) == 5
    assert gcd(13, 169) == 13


def test_returns_int():
    assert isinstance(gcd(12, 18), int)
    assert isinstance(gcd(0, 3), int)


def test_fibonacci_worst_case():
    assert gcd(832040, 514229) == 1
    assert gcd(832040, 317811) == 1
