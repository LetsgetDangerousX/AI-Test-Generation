import pytest

from hanoi import hanoi

PAIRS = [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)]


def simulate(height, start, end, steps):
    """Replay the steps, checking legality, and return the final pegs."""
    pegs = {1: [], 2: [], 3: []}
    pegs[start] = list(range(height, 0, -1))
    for source, target in steps:
        assert source in (1, 2, 3)
        assert target in (1, 2, 3)
        assert source != target
        assert pegs[source], "moved from an empty peg"
        disk = pegs[source].pop()
        assert not pegs[target] or pegs[target][-1] > disk
        pegs[target].append(disk)
    return pegs


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_zero_is_empty(start, end):
    assert hanoi(0, start, end) == []


@pytest.mark.parametrize("peg", [1, 2, 3])
def test_height_zero_same_peg_is_empty(peg):
    assert hanoi(0, peg, peg) == []


def test_height_zero_with_defaults():
    assert hanoi(0) == []


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_one_is_single_direct_move(start, end):
    assert hanoi(1, start, end) == [(start, end)]


@pytest.mark.parametrize(
    "start,end,helper",
    [(1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1)],
)
def test_height_two_exact_moves(start, end, helper):
    assert hanoi(2, start, end) == [
        (start, helper),
        (start, end),
        (helper, end),
    ]


def test_height_three_default_exact_moves():
    assert hanoi(3) == [
        (1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3),
    ]


def test_height_three_from_two_to_one_exact_moves():
    assert hanoi(3, 2, 1) == [
        (2, 1), (2, 3), (1, 3), (2, 1), (3, 2), (3, 1), (2, 1),
    ]


def test_height_four_default_exact_moves():
    assert hanoi(4) == [
        (1, 2), (1, 3), (2, 3), (1, 2), (3, 1), (3, 2), (1, 2), (1, 3),
        (2, 3), (2, 1), (3, 1), (2, 3), (1, 2), (1, 3), (2, 3),
    ]


def test_default_start_and_end():
    assert hanoi(1) == [(1, 3)]


def test_default_end_with_explicit_start():
    assert hanoi(1, 2) == [(2, 3)]


def test_keyword_end_uses_default_start():
    assert hanoi(1, end=2) == [(1, 2)]


def test_keyword_arguments():
    assert hanoi(height=2, start=3, end=1) == [(3, 2), (3, 1), (2, 1)]


@pytest.mark.parametrize("height", range(0, 11))
def test_number_of_moves_is_minimal(height):
    assert len(hanoi(height)) == 2 ** height - 1


@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("height", range(1, 8))
def test_moves_are_legal_and_solve_puzzle(height, start, end):
    steps = hanoi(height, start, end)
    assert len(steps) == 2 ** height - 1
    pegs = simulate(height, start, end, steps)
    expected = {1: [], 2: [], 3: []}
    expected[end] = list(range(height, 0, -1))
    assert pegs == expected


@pytest.mark.parametrize("start,end", PAIRS)
def test_middle_move_transfers_largest_disk(start, end):
    steps = hanoi(5, start, end)
    assert steps[15] == (start, end)


def test_large_height_solves_puzzle():
    steps = hanoi(12, 3, 2)
    assert len(steps) == 4095
    assert simulate(12, 3, 2, steps) == {
        1: [],
        2: list(range(12, 0, -1)),
        3: [],
    }


def test_returns_list_of_tuples():
    steps = hanoi(3)
    assert isinstance(steps, list)
    assert all(isinstance(step, tuple) and len(step) == 2 for step in steps)


def test_returned_list_is_fresh_between_calls():
    first = hanoi(2)
    first.append((9, 9))
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_empty_result_is_fresh_between_calls():
    first = hanoi(0)
    first.append((9, 9))
    assert hanoi(0) == []
