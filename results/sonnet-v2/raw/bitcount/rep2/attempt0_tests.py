import sys

import pytest

from bitcount import bitcount

MAX_TRACED_LINES = 100_000


def guarded_bitcount(n):
    """Call bitcount, failing fast instead of hanging on a non-terminating loop."""
    executed = 0

    def tracer(frame, event, arg):
        nonlocal executed
        if event == "line":
            executed += 1
            if executed > MAX_TRACED_LINES:
                raise AssertionError("bitcount did not terminate in time")
        return tracer

    previous = sys.gettrace()
    sys.settrace(tracer)
    try:
        return bitcount(n)
    finally:
        sys.settrace(previous)


def test_zero_has_no_set_bits():
    assert guarded_bitcount(0) == 0


def test_one_has_one_set_bit():
    assert guarded_bitcount(1) == 1


def test_spec_example_127():
    assert guarded_bitcount(127) == 7


def test_spec_example_128():
    assert guarded_bitcount(128) == 1


@pytest.mark.parametrize(
    "n, expected",
    [
        (2, 1),
        (3, 2),
        (4, 1),
        (5, 2),
        (6, 2),
        (7, 3),
        (8, 1),
        (9, 2),
        (10, 2),
        (11, 3),
        (12, 2),
        (13, 3),
        (14, 3),
        (15, 4),
        (16, 1),
        (255, 8),
        (256, 1),
        (257, 2),
        (1023, 10),
        (1024, 1),
        (12345, 6),
    ],
)
def test_small_values(n, expected):
    assert guarded_bitcount(n) == expected


@pytest.mark.parametrize("k", [0, 1, 7, 8, 15, 16, 31, 32, 63, 64, 128, 1000])
def test_power_of_two_has_one_set_bit(k):
    assert guarded_bitcount(1 << k) == 1


@pytest.mark.parametrize("k", [1, 2, 7, 8, 16, 31, 32, 63, 64, 128, 1000])
def test_all_ones_has_k_set_bits(k):
    assert guarded_bitcount((1 << k) - 1) == k


@pytest.mark.parametrize("k", [1, 8, 32, 64, 500])
def test_power_of_two_plus_one_has_two_set_bits(k):
    assert guarded_bitcount((1 << k) + 1) == 2


@pytest.mark.parametrize(
    "n, expected",
    [
        (0xAAAAAAAA, 16),
        (0x55555555, 16),
        (0xF0F0F0F0, 16),
        (0x80000001, 2),
        (0xFFFFFFFF, 32),
        (0xDEADBEEF, 24),
        (0xFFFFFFFFFFFFFFFF, 64),
    ],
)
def test_bit_patterns(n, expected):
    assert guarded_bitcount(n) == expected


def test_sparse_large_integer():
    n = (1 << 2000) | (1 << 1000) | (1 << 3)
    assert guarded_bitcount(n) == 3


def test_matches_binary_string_for_range():
    actual = [bitcount(n) for n in range(0, 2048)] if guarded_bitcount(2047) == 11 else []
    expected = [bin(n).count("1") for n in range(0, 2048)]
    assert actual == expected


def test_boolean_true_counts_as_one():
    assert guarded_bitcount(True) == 1


def test_repeated_calls_do_not_accumulate():
    assert guarded_bitcount(7) == 3
    assert guarded_bitcount(7) == 3
