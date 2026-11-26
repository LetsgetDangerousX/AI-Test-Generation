import random

import pytest

from possible_change import possible_change


def reference_count(coins, total):
    """Independent bottom-up DP used to cross-check the recursive implementation."""
    if total < 0:
        return 0
    ways = [1] + [0] * total
    for coin in coins:
        for amount in range(coin, total + 1):
            ways[amount] += ways[amount - coin]
    return ways[total]


# ---------- Spec example ----------

def test_spec_example_eleven_with_us_coins():
    assert possible_change([1, 5, 10, 25], 11) == 4


def test_spec_example_enumerated_ways_are_exactly_four():
    # The four ways listed in the spec, verified by brute force enumeration.
    coins = [1, 5, 10, 25]
    total = 11
    count = 0
    for a in range(total + 1):
        for b in range(total // 5 + 1):
            for c in range(total // 10 + 1):
                for d in range(total // 25 + 1):
                    if a + 5 * b + 10 * c + 25 * d == total:
                        count += 1
    assert count == 4
    assert possible_change(coins, total) == count


# ---------- Total of zero ----------

@pytest.mark.parametrize("coins", [[], [1], [1, 5, 10, 25], [2, 3, 7], [100]])
def test_zero_total_returns_one_for_any_coins(coins):
    assert possible_change(coins, 0) == 1


def test_zero_total_with_empty_coins_returns_one():
    assert possible_change([], 0) == 1


# ---------- Negative totals ----------

@pytest.mark.parametrize("total", [-1, -5, -11, -100])
def test_negative_total_returns_zero(total):
    assert possible_change([1, 5, 10, 25], total) == 0


@pytest.mark.parametrize("total", [-1, -7])
def test_negative_total_with_empty_coins_returns_zero(total):
    assert possible_change([], total) == 0


# ---------- Empty coin list ----------

@pytest.mark.parametrize("total", [1, 2, 10, 99])
def test_empty_coins_positive_total_returns_zero(total):
    assert possible_change([], total) == 0


# ---------- Single coin denomination ----------

@pytest.mark.parametrize("total", [1, 2, 3, 4, 5, 10, 37, 200])
def test_single_unit_coin_always_one_way(total):
    assert possible_change([1], total) == 1


@pytest.mark.parametrize(
    "total,expected",
    [(0, 1), (1, 0), (2, 1), (3, 0), (4, 1), (5, 0), (6, 1), (7, 0), (100, 1), (101, 0)],
)
def test_single_coin_two(total, expected):
    assert possible_change([2], total) == expected


@pytest.mark.parametrize("total,expected", [(0, 1), (4, 0), (5, 1), (10, 1), (15, 1), (11, 0)])
def test_single_coin_five(total, expected):
    assert possible_change([5], total) == expected


# ---------- Coin larger than total / coin equal to total ----------

def test_coin_larger_than_total_gives_zero():
    assert possible_change([10], 5) == 0


def test_coin_equal_to_total_gives_one():
    assert possible_change([5], 5) == 1


def test_all_coins_larger_than_total_gives_zero():
    assert possible_change([10, 25, 50], 9) == 0


def test_only_coin_matching_total_among_larger_coins():
    # Only the coin 3 can be used at total 3; the others are too large.
    assert possible_change([3, 4, 5], 3) == 1


# ---------- Small hand-verified cases ----------

@pytest.mark.parametrize("total", list(range(0, 11)))
def test_coins_one_and_two_match_formula(total):
    # Number of ways to write total as a sum of 1s and 2s is total // 2 + 1.
    assert possible_change([1, 2], total) == total // 2 + 1


def test_coins_one_two_five_total_five():
    # {5}, {2,2,1}, {2,1,1,1}, {1,1,1,1,1}
    assert possible_change([1, 2, 5], 5) == 4


def test_coins_one_two_three_total_four():
    # {3,1}, {2,2}, {2,1,1}, {1,1,1,1}
    assert possible_change([1, 2, 3], 4) == 4


@pytest.mark.parametrize(
    "total,expected",
    [(0, 1), (1, 0), (3, 1), (5, 1), (6, 1), (7, 0), (8, 1), (9, 1), (10, 1), (11, 1), (15, 2)],
)
def test_coins_three_and_five(total, expected):
    assert possible_change([3, 5], total) == expected


def test_coins_two_and_three_total_seven():
    # 2+2+3 and 7 is not reachable as 2a+3b with only one solution? 2*2+3 = 7 -> one way.
    assert possible_change([2, 3], 7) == 1


def test_coins_two_and_three_total_six():
    # {3,3}, {2,2,2}
    assert possible_change([2, 3], 6) == 2


# ---------- Standard known results ----------

def test_one_dollar_with_pennies_nickels_dimes_quarters():
    assert possible_change([1, 5, 10, 25], 100) == 242


def test_one_dollar_with_pennies_nickels_dimes_quarters_half_dollars():
    assert possible_change([1, 5, 10, 25, 50], 100) == 292


def test_unit_coin_with_large_total_stays_within_recursion_limit():
    assert possible_change([1], 200) == 1


# ---------- Ordering and container behaviour ----------

@pytest.mark.parametrize(
    "coins",
    [
        [1, 5, 10, 25],
        [25, 10, 5, 1],
        [10, 1, 25, 5],
        [5, 25, 1, 10],
    ],
)
def test_result_independent_of_coin_order(coins):
    assert possible_change(coins, 11) == 4


def test_tuple_input_matches_list_input():
    assert possible_change((1, 5, 10, 25), 11) == possible_change([1, 5, 10, 25], 11) == 4


def test_input_list_is_not_mutated():
    coins = [1, 5, 10, 25]
    snapshot = list(coins)
    possible_change(coins, 11)
    assert coins == snapshot


def test_return_type_is_int():
    result = possible_change([1, 5, 10, 25], 11)
    assert isinstance(result, int)
    assert not isinstance(result, bool)


# ---------- Consistency with a naive reference ----------

_RNG = random.Random(20240601)
_RANDOM_CASES = []
for _ in range(60):
    _k = _RNG.randint(1, 5)
    _coins = sorted(_RNG.sample(range(1, 11), _k))
    _total = _RNG.randint(0, 30)
    _RANDOM_CASES.append((_coins, _total))


@pytest.mark.parametrize("coins,total", _RANDOM_CASES)
def test_matches_reference_dp_on_seeded_random_cases(coins, total):
    assert possible_change(coins, total) == reference_count(coins, total)


@pytest.mark.parametrize("total", [0, 1, 2, 7, 13, 25])
def test_matches_reference_for_fixed_coin_set(total):
    coins = [2, 3, 7]
    assert possible_change(coins, total) == reference_count(coins, total)
