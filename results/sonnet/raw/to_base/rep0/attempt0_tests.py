import string
import pytest
from to_base import to_base


ALPHABET = string.digits + string.ascii_uppercase


def reference(num, b):
    out = ''
    while num > 0:
        out = ALPHABET[num % b] + out
        num //= b
    return out


def test_spec_example():
    assert to_base(31, 16) == '1F'


@pytest.mark.parametrize("num,b,expected", [
    (1, 2, '1'),
    (2, 2, '10'),
    (3, 2, '11'),
    (5, 2, '101'),
    (8, 2, '1000'),
    (255, 2, '11111111'),
    (256, 2, '100000000'),
    (8, 8, '10'),
    (64, 8, '100'),
    (10, 10, '10'),
    (12345, 10, '12345'),
    (255, 16, 'FF'),
    (16, 16, '10'),
    (15, 16, 'F'),
    (4096, 16, '1000'),
    (35, 36, 'Z'),
    (36, 36, '10'),
    (10, 36, 'A'),
    (1295, 36, 'ZZ'),
    (1296, 36, '100'),
    (9, 10, '9'),
    (9, 9, '10'),
    (8, 9, '8'),
    (100, 3, '10201'),
    (100, 7, '202'),
])
def test_known_values(num, b, expected):
    assert to_base(num, b) == expected


@pytest.mark.parametrize("b", range(2, 37))
def test_single_digit_values_each_base(b):
    for d in range(1, b):
        assert to_base(d, b) == ALPHABET[d]


@pytest.mark.parametrize("b", range(2, 37))
def test_base_itself_is_10(b):
    assert to_base(b, b) == '10'


@pytest.mark.parametrize("b", range(2, 37))
def test_roundtrip_with_int(b):
    for n in (1, 7, 100, 999, 123456, 10**9):
        s = to_base(n, b)
        assert int(s, b) == n
        assert s == reference(n, b)


def test_large_number():
    n = 2**100
    assert to_base(n, 2) == '1' + '0' * 100
    assert to_base(n, 16) == '1' + '0' * 25


def test_uppercase_letters():
    s = to_base(10**12, 36)
    assert s == s.upper()
    assert s == reference(10**12, 36)


def test_returns_str():
    assert isinstance(to_base(5, 2), str)


def test_no_leading_zero():
    for n in range(1, 200):
        assert not to_base(n, 2).startswith('0')


def test_digit_order_most_significant_first():
    assert to_base(6, 2) == '110'
    assert to_base(0x1A2B, 16) == '1A2B'
    assert to_base(1 * 36**2 + 2 * 36 + 3, 36) == '123'


def test_exhaustive_small_range():
    for b in (2, 3, 5, 8, 16, 36):
        for n in range(1, 300):
            assert to_base(n, b) == reference(n, b)
