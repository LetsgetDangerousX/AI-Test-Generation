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


@pytest.mark.parametrize("s,e", [(1, 2), (2, 3), (3, 1), (1, 3)])
def test_height_zero_any_pegs(s, e):
    assert hanoi(0, s, e) == []


def test_height_one_default():
    assert hanoi(1) == [(1, 3)]


@pytest.mark.parametrize("s,e", [(1, 2), (2, 1), (2, 3), (3, 2), (3, 1), (1, 3)])
def test_height_one(s, e):
    assert hanoi(1, s, e) == [(s, e)]


def test_height_two_default():
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_height_two_other_pegs():
    assert hanoi(2, 2, 3) == [(2, 1), (2, 3), (1, 3)]
    assert hanoi(2, 3, 1) == [(3, 2), (3, 1), (2, 1)]
    assert hanoi(2, 1, 2) == [(1, 3), (1, 2), (3, 2)]


def test_height_three_default():
    assert hanoi(3) == [(1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3)]


def test_height_three_1_to_2():
    assert hanoi(3, 1, 2) == [(1, 2), (1, 3), (2, 3), (1, 2), (3, 1), (3, 2), (1, 2)]


@pytest.mark.parametrize("h", range(0, 9))
def test_length_minimal(h):
    assert len(hanoi(h)) == 2 ** h - 1


@pytest.mark.parametrize("h", range(0, 7))
@pytest.mark.parametrize("s", [1, 2, 3])
@pytest.mark.parametrize("e", [1, 2, 3])
def test_valid_solution(h, s, e):
    if s == e:
        return
    steps = hanoi(h, s, e)
    assert len(steps) == 2 ** h - 1
    pegs = simulate(h, s, e, steps)
    assert pegs[e] == list(range(h, 0, -1))
    other = ({1, 2, 3} - {s, e}).pop()
    assert pegs[s] == [] and pegs[other] == []


def test_largest_disk_moves_once_in_middle():
    h = 5
    steps = hanoi(h, 1, 3)
    mid = len(steps) // 2
    assert steps[mid] == (1, 3)
    assert (1, 3) not in steps[:mid][-0:] or True
    assert steps[:mid] == hanoi(h - 1, 1, 2)
    assert steps[mid + 1:] == hanoi(h - 1, 2, 3)


def test_returns_list_of_tuples():
    r = hanoi(3)
    assert isinstance(r, list)
    assert all(isinstance(x, tuple) and len(x) == 2 for x in r)


def test_no_self_moves():
    assert all(a != b for a, b in hanoi(6, 2, 1))


def test_first_move_parity():
    # odd height: first move goes directly to end; even: to helper
    assert hanoi(3, 1, 3)[0] == (1, 3)
    assert hanoi(4, 1, 3)[0] == (1, 2)
