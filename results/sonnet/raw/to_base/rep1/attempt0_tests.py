import string
import pytest
from to_base import to_base


def reference(num, b):
    alphabet = string.digits + string.ascii_uppercase
    out = ''
    while num > 0:
        out = alphabet[num % b] + out
        num //= b
    return out


def test_spec_example():
    assert to_base(31, 16) == '1F'


@pytest.mark.parametrize("num,b,expected", [
    (1, 2, '1'),
    (2, 2, '10'),
    (3, 2, '11'),
    (4, 2, '100'),
    (5, 2, '101'),
    (255, 2, '11111111'),
    (256, 2, '100000000'),
    (8, 8, '10'),
    (64, 8, '100'),
    (10, 10, '10'),
    (12345, 10, '12345'),
    (255, 16, 'FF'),
    (256, 16, '100'),
    (10, 16, 'A'),
    (15, 16, 'F'),
    (16, 16, '10'),
    (35, 36, 'Z'),
    (36, 36, '10'),
    (10, 36, 'A'),
    (9, 36, '9'),
    (1295, 36, 'ZZ'),
    (1296, 36, '100'),
    (100, 7, '202'),
    (1000, 3, '1101001'),
])
def test_known_values(num, b, expected):
    assert to_base(num, b) == expected


@pytest.mark.parametrize("b", range(2, 37))
def test_one_in_every_base(b):
    assert to_base(1, b) == '1'


@pytest.mark.parametrize("b", range(2, 37))
def test_base_itself_is_10(b):
    assert to_base(b, b) == '10'


@pytest.mark.parametrize("b", range(2, 37))
def test_b_minus_one_single_digit(b):
    alphabet = string.digits + string.ascii_uppercase
    assert to_base(b - 1, b) == alphabet[b - 1]


@pytest.mark.parametrize("b", range(2, 37))
def test_matches_reference_and_roundtrip(b):
    for n in (1, 7, 100, 999, 123456, 2**40 + 5):
        r = to_base(n, b)
        assert r == reference(n, b)
        assert int(r, b) == n


def test_uppercase_letters():
    r = to_base(0xABCDEF, 16)
    assert r == 'ABCDEF'


def test_large_number():
    assert to_base(2**64, 2) == '1' + '0' * 64
    assert to_base(2**64 - 1, 16) == 'F' * 16


def test_no_leading_zeros():
    assert not to_base(1000, 2).startswith('0')
    assert not to_base(36 ** 3, 36).startswith('0')


def test_returns_str():
    assert isinstance(to_base(5, 2), str)


def test_digit_order_most_significant_first():
    assert to_base(6, 2) == '110'
    assert to_base(0x1A2B, 16) == '1A2B'
