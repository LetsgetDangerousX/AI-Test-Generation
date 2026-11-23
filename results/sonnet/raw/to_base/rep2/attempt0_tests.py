import pytest
from to_base import to_base


def ref(num, b):
    digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    out = ""
    while num > 0:
        out = digits[num % b] + out
        num //= b
    return out


@pytest.mark.parametrize(
    "num,b,expected",
    [
        (31, 16, "1F"),
        (1, 2, "1"),
        (2, 2, "10"),
        (3, 2, "11"),
        (8, 2, "1000"),
        (255, 2, "11111111"),
        (256, 2, "100000000"),
        (8, 8, "10"),
        (64, 8, "100"),
        (10, 10, "10"),
        (12345, 10, "12345"),
        (255, 16, "FF"),
        (10, 16, "A"),
        (15, 16, "F"),
        (16, 16, "10"),
        (35, 36, "Z"),
        (36, 36, "10"),
        (1295, 36, "ZZ"),
        (1296, 36, "100"),
        (10, 11, "A"),
        (9, 36, "9"),
        (10, 36, "A"),
        (1, 36, "1"),
        (35, 2, "100011"),
        (100, 7, "202"),
        (3735928559, 16, "DEADBEEF"),
    ],
)
def test_known_values(num, b, expected):
    assert to_base(num, b) == expected


def test_returns_string():
    assert isinstance(to_base(5, 3), str)


@pytest.mark.parametrize("b", range(2, 37))
def test_all_bases_match_reference_and_roundtrip(b):
    for num in [1, 2, b - 1, b, b + 1, b * b - 1, b * b, b * b + 1, 999, 123456]:
        if num < 1:
            continue
        r = to_base(num, b)
        assert r == ref(num, b)
        assert int(r, b) == num
        assert not r.startswith("0")


@pytest.mark.parametrize("b", range(2, 37))
def test_single_digit_values(b):
    for d in range(1, b):
        assert to_base(d, b) == "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"[d]


def test_large_number():
    n = 2**100 + 12345
    assert to_base(n, 2) == bin(n)[2:]
    assert to_base(n, 16) == hex(n)[2:].upper()
    assert to_base(n, 8) == oct(n)[2:]


def test_uppercase_only():
    assert to_base(10**6, 36) == "LFLS"
    assert to_base(46655, 36) == "ZZZ"
