import pytest

from possible_change import possible_change


# --- Spec example ---------------------------------------------------------

def test_spec_example_us_coins_for_11():
    assert possible_change([1, 5, 10, 25], 11) == 4


# --- Base cases: total == 0 -----------------------------------------------

@pytest.mark.parametrize("coins", [
    [],
    [1],
    [1, 5, 10, 25],
    [7, 3],
    [100],
])
def test_zero_total_has_exactly_one_way(coins):
    assert possible_change(coins, 0) == 1


def test_zero_total_with_empty_coins_is_one():
    assert possible_change([], 0) == 1


# --- Base cases: no coins / negative totals --------------------------------

@pytest.mark.parametrize("total", [1, 2, 5, 100])
def test_positive_total_with_no_coins_is_zero(total):
    assert possible_change([], total) == 0


@pytest.mark.parametrize("total", [-1, -5, -100])
def test_negative_total_is_zero(total):
    assert possible_change([1, 5, 10, 25], total) == 0


@pytest.mark.parametrize("total", [-1, -7])
def test_negative_total_with_no_coins_is_zero(total):
    assert possible_change([], total) == 0


@pytest.mark.parametrize("total", [-1, -2, -50])
def test_negative_total_with_single_coin_is_zero(total):
    assert possible_change([1], total) == 0


# --- Single denomination ---------------------------------------------------

@pytest.mark.parametrize("total", [0, 1, 2, 3, 10, 200])
def test_single_coin_of_one_always_one_way(total):
    assert possible_change([1], total) == 1


@pytest.mark.parametrize("total,expected", [
    (7, 1),
    (14, 1),
    (21, 1),
    (13, 0),
    (8, 0),
    (6, 0),
])
def test_single_coin_of_seven(total, expected):
    assert possible_change([7], total) == expected


def test_single_coin_equal_to_total():
    assert possible_change([5], 5) == 1


def test_single_coin_larger_than_total():
    assert possible_change([10], 5) == 0


def test_single_coin_100_for_100():
    assert possible_change([100], 100) == 1


def test_single_coin_100_for_50():
    assert possible_change([100], 50) == 0


# --- Coins larger than total / boundary -----------------------------------

def test_all_coins_larger_than_total():
    assert possible_change([10, 25], 5) == 0


def test_coin_exactly_total_counts_as_one_way():
    assert possible_change([10, 25], 10) == 1


def test_coin_just_above_total_is_ignored():
    assert possible_change([2, 3], 1) == 0


# --- Small hand-verified cases --------------------------------------------

@pytest.mark.parametrize("coins,total,expected", [
    ([2], 3, 0),
    ([2], 4, 1),
    ([3], 10, 0),
    ([3, 7], 10, 1),
    ([2, 4, 8], 3, 0),
    ([3, 5], 7, 0),
    ([3, 5], 8, 1),
    ([3, 5], 15, 2),
    ([2, 3], 6, 2),
    ([5, 10], 10, 2),
    ([1, 2], 4, 3),
    ([1, 2, 5], 5, 4),
    ([1, 2, 3], 4, 4),
    ([2, 3, 5], 10, 4),
])
def test_small_hand_verified_cases(coins, total, expected):
    assert possible_change(coins, total) == expected


# --- Parametric family: coins [1, 2] counts floor(n/2) + 1 ---------------

@pytest.mark.parametrize("n", range(0, 16))
def test_ones_and_twos_match_closed_form(n):
    assert possible_change([1, 2], n) == n // 2 + 1


def test_ones_and_twos_larger_total():
    assert possible_change([1, 2], 200) == 101


# --- US coin system known values -----------------------------------------

@pytest.mark.parametrize("total,expected", [
    (1, 1),
    (4, 1),
    (5, 2),
    (10, 4),
    (11, 4),
    (25, 13),
    (50, 49),
])
def test_us_coins_known_values(total, expected):
    assert possible_change([1, 5, 10, 25], total) == expected


# --- Order independence ----------------------------------------------------

@pytest.mark.parametrize("coins", [
    [1, 5, 10, 25],
    [25, 10, 5, 1],
    [5, 1, 25, 10],
    [10, 25, 1, 5],
])
def test_coin_order_does_not_change_result(coins):
    assert possible_change(coins, 11) == 4


@pytest.mark.parametrize("coins", [
    [2, 3, 5],
    [5, 3, 2],
    [3, 5, 2],
])
def test_order_independence_for_other_coin_sets(coins):
    assert possible_change(coins, 10) == 4


# --- Input types -----------------------------------------------------------

def test_tuple_coins_are_accepted():
    assert possible_change((1, 5), 6) == 2


def test_tuple_coins_match_list_result():
    assert possible_change((1, 5, 10, 25), 11) == possible_change([1, 5, 10, 25], 11)


def test_input_list_is_not_mutated():
    coins = [1, 5, 10, 25]
    possible_change(coins, 11)
    assert coins == [1, 5, 10, 25]


def test_return_value_is_int():
    result = possible_change([1, 5, 10, 25], 11)
    assert isinstance(result, int)
    assert not isinstance(result, bool)


# --- Monotonicity under added coins (exact values) -------------------------

def test_adding_coin_increases_count_exactly():
    assert possible_change([1, 5], 10) == 3
    assert possible_change([1, 5, 10], 10) == 4


def test_adding_larger_coin_that_fits_exactly():
    assert possible_change([1, 2], 3) == 2
    assert possible_change([1, 2, 3], 3) == 3
