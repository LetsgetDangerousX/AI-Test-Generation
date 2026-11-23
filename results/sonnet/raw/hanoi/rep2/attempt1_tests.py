import pytest
from hanoi import hanoi


def simulate(height, start, end, steps):
    pegs = {1: [], 2: [], 3: []}
    pegs[start] = list(range(height, 0, -1))
    for a, b in steps:
        assert a in pegs and b in pegs
        assert pegs[a], "moving from empty peg"
        disk = pegs[a].pop()
        if pegs[b]:
            assert pegs[b][-1] > disk, "larger disk on smaller"
        pegs[b].append(disk)
    return pegs


def test_zero_height():
    assert hanoi(0) == []
    assert hanoi(0, 2, 3) == []


def test_height_one_default():
    assert hanoi(1) == [(1, 3)]


def test_height_two_default():
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_height_three_default():
    assert hanoi(3) == [(1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3)]


def test_height_two_custom():
    assert hanoi(2, 1, 2) == [(1, 3), (1, 2), (3, 2)]
    assert hanoi(2, 3, 1) == [(3, 2), (3, 1), (2, 1)]
    assert hanoi(2, 2, 3) == [(2, 1), (2, 3), (1, 3)]


@pytest.mark.parametrize("start,end", [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)])
def test_height_one_all_pairs(start, end):
    assert hanoi(1, start, end) == [(start, end)]


@pytest.mark.parametrize("h", range(0, 9))
def test_optimal_length(h):
    assert len(hanoi(h)) == 2 ** h - 1


@pytest.mark.parametrize("start,end", [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)])
@pytest.mark.parametrize("h", range(0, 7))
def test_valid_solution(h, start, end):
    steps = hanoi(h, start, end)
    assert len(steps) == 2 ** h - 1
    pegs = simulate(h, start, end, steps)
    assert pegs[end] == list(range(h, 0, -1))
    other = ({1, 2, 3} - {start, end}).pop()
    assert pegs[other] == []
    assert pegs[start] == []


def test_first_move_parity():
    # smallest disk moves first: odd height -> to end, even height -> to helper
    assert hanoi(3, 1, 2)[0] == (1, 2)
    assert hanoi(4, 1, 3)[0] == (1, 2)
    assert hanoi(4, 1, 2)[0] == (1, 3)
    assert hanoi(4, 2, 3)[0] == (2, 1)


def test_last_move_into_end():
    for h in range(1, 6):
        assert hanoi(h, 1, 3)[-1][1] == 3
        assert hanoi(h, 3, 2)[-1][1] == 2


def test_returns_list_of_tuples():
    r = hanoi(2)
    assert isinstance(r, list)
    assert all(isinstance(s, tuple) and len(s) == 2 for s in r)


def test_middle_move_is_start_to_end():
    for h in range(1, 6):
        s = hanoi(h, 2, 3)
        assert s[len(s) // 2] == (2, 3)


def test_height_four_exact():
    expected = [
        (1, 2), (1, 3), (2, 3), (1, 2), (3, 1), (3, 2), (1, 2),
        (1, 3), (2, 3), (2, 1), (3, 1), (2, 3), (1, 2), (1, 3), (2, 3),
    ]
    assert hanoi(4) == expected


def test_no_move_has_same_source_and_target():
    for h in range(0, 7):
        assert all(a != b for a, b in hanoi(h, 2, 1))
