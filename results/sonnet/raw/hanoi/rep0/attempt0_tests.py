import pytest
from hanoi import hanoi


def simulate(height, start, end, steps):
    pegs = {1: [], 2: [], 3: []}
    pegs[start] = list(range(height, 0, -1))
    for a, b in steps:
        assert pegs[a], "moving from empty peg"
        d = pegs[a].pop()
        if pegs[b]:
            assert pegs[b][-1] > d, "larger disk on smaller"
        pegs[b].append(d)
    return pegs


def test_height_zero():
    assert hanoi(0) == []
    assert hanoi(0, 2, 3) == []


def test_height_one_default():
    assert hanoi(1) == [(1, 3)]


def test_height_two_default():
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_height_three_default():
    assert hanoi(3) == [(1, 3), (1, 2), (3, 2), (1, 3),
                        (2, 1), (2, 3), (1, 3)]


@pytest.mark.parametrize("start,end", [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)])
def test_height_one_all_pairs(start, end):
    assert hanoi(1, start, end) == [(start, end)]


@pytest.mark.parametrize("start,end,helper", [(1, 2, 3), (1, 3, 2), (2, 1, 3),
                                              (2, 3, 1), (3, 1, 2), (3, 2, 1)])
def test_height_two_all_pairs(start, end, helper):
    assert hanoi(2, start, end) == [(start, helper), (start, end), (helper, end)]


def test_height_two_explicit_start_end():
    assert hanoi(2, 2, 3) == [(2, 1), (2, 3), (1, 3)]


@pytest.mark.parametrize("height", range(0, 9))
@pytest.mark.parametrize("start,end", [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)])
def test_valid_and_optimal(height, start, end):
    steps = hanoi(height, start, end)
    assert len(steps) == 2 ** height - 1
    pegs = simulate(height, start, end, steps)
    assert pegs[end] == list(range(height, 0, -1))
    other = ({1, 2, 3} - {start, end}).pop()
    assert pegs[start] == []
    assert pegs[other] == []


def test_large_height_count():
    assert len(hanoi(12)) == 4095


def test_first_and_last_moves():
    steps = hanoi(4, 1, 3)
    # smallest-disk parity: with even height first move goes to helper
    assert steps[0] == (1, 2)
    assert steps[-1] == (2, 3)
    assert steps[7] == (1, 3)


def test_returns_list_of_tuples():
    r = hanoi(3)
    assert isinstance(r, list)
    assert all(isinstance(s, tuple) and len(s) == 2 for s in r)
    assert all(a != b for a, b in r)
