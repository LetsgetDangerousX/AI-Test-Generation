from itertools import permutations

import pytest

from hanoi import hanoi

PEG_PAIRS = list(permutations((1, 2, 3), 2))


def simulate(height, start, steps):
    """Apply the steps, checking each is legal, and return the final pegs."""
    pegs = {1: [], 2: [], 3: []}
    pegs[start] = list(range(height, 0, -1))
    for source, target in steps:
        assert source in pegs
        assert target in pegs
        assert source != target
        assert pegs[source], "moved from an empty peg"
        disk = pegs[source].pop()
        assert not pegs[target] or pegs[target][-1] > disk
        pegs[target].append(disk)
    return pegs


@pytest.mark.parametrize("start", [1, 2, 3])
@pytest.mark.parametrize("end", [1, 2, 3])
def test_zero_height_needs_no_steps(start, end):
    assert hanoi(0, start, end) == []


def test_zero_height_with_default_pegs():
    assert hanoi(0) == []


@pytest.mark.parametrize("start,end", PEG_PAIRS)
def test_single_disk_moves_directly(start, end):
    assert hanoi(1, start, end) == [(start, end)]


@pytest.mark.parametrize(
    "start,end,expected",
    [
        (1, 2, [(1, 3), (1, 2), (3, 2)]),
        (1, 3, [(1, 2), (1, 3), (2, 3)]),
        (2, 1, [(2, 3), (2, 1), (3, 1)]),
        (2, 3, [(2, 1), (2, 3), (1, 3)]),
        (3, 1, [(3, 2), (3, 1), (2, 1)]),
        (3, 2, [(3, 1), (3, 2), (1, 2)]),
    ],
)
def test_two_disks_exact_steps(start, end, expected):
    assert hanoi(2, start, end) == expected


def test_three_disks_exact_steps():
    assert hanoi(3, 1, 3) == [
        (1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3),
    ]


def test_three_disks_other_pegs_exact_steps():
    assert hanoi(3, 2, 1) == [
        (2, 1), (2, 3), (1, 3), (2, 1), (3, 2), (3, 1), (2, 1),
    ]


def test_four_disks_exact_steps():
    assert hanoi(4, 1, 3) == [
        (1, 2), (1, 3), (2, 3), (1, 2), (3, 1), (3, 2), (1, 2),
        (1, 3),
        (2, 3), (2, 1), (3, 1), (2, 3), (1, 2), (1, 3), (2, 3),
    ]


def test_default_pegs_are_one_to_three():
    assert hanoi(1) == [(1, 3)]
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_default_end_is_three():
    assert hanoi(1, 2) == [(2, 3)]
    assert hanoi(2, start=2) == [(2, 1), (2, 3), (1, 3)]


def test_default_start_is_one():
    assert hanoi(1, end=2) == [(1, 2)]
    assert hanoi(2, end=2) == [(1, 3), (1, 2), (3, 2)]


def test_keyword_arguments():
    assert hanoi(height=1, start=3, end=2) == [(3, 2)]


@pytest.mark.parametrize("height", range(0, 11))
@pytest.mark.parametrize("start,end", PEG_PAIRS)
def test_solution_is_legal_and_complete(height, start, end):
    steps = hanoi(height, start, end)
    pegs = simulate(height, start, steps)
    expected = {1: [], 2: [], 3: []}
    expected[end] = list(range(height, 0, -1))
    assert pegs == expected


@pytest.mark.parametrize(
    "height,count",
    [(0, 0), (1, 1), (2, 3), (3, 7), (4, 15), (5, 31), (10, 1023), (15, 32767)],
)
def test_solution_is_shortest(height, count):
    assert len(hanoi(height)) == count


@pytest.mark.parametrize("start,end", PEG_PAIRS)
def test_middle_step_moves_largest_disk(start, end):
    steps = hanoi(5, start, end)
    assert steps[15] == (start, end)


def test_returns_list_of_tuples():
    steps = hanoi(3)
    assert isinstance(steps, list)
    assert all(isinstance(step, tuple) and len(step) == 2 for step in steps)


@pytest.mark.parametrize("height", [0, 3])
def test_each_call_returns_fresh_list(height):
    first = hanoi(height)
    expected = list(first)
    first.append((9, 9))
    second = hanoi(height)
    assert second == expected
    assert second is not first
