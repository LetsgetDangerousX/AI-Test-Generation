import pytest

from hanoi import hanoi


PAIRS = [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)]


def other_peg(a, b):
    return 6 - a - b


def simulate(height, start, steps):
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


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_zero_has_no_steps(start, end):
    assert hanoi(0, start, end) == []


@pytest.mark.parametrize("peg", [1, 2, 3])
def test_height_zero_same_start_and_end(peg):
    assert hanoi(0, peg, peg) == []


def test_height_zero_with_defaults():
    assert hanoi(0) == []


@pytest.mark.parametrize("height", [-1, -5])
def test_negative_height_returns_empty_list(height):
    assert hanoi(height) == []


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_one_is_single_direct_move(start, end):
    assert hanoi(1, start, end) == [(start, end)]


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_two_exact_steps(start, end):
    helper = other_peg(start, end)
    assert hanoi(2, start, end) == [
        (start, helper),
        (start, end),
        (helper, end),
    ]


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_three_exact_steps(start, end):
    helper = other_peg(start, end)
    assert hanoi(3, start, end) == [
        (start, end),
        (start, helper),
        (end, helper),
        (start, end),
        (helper, start),
        (helper, end),
        (start, end),
    ]


def test_height_four_default_exact_steps():
    assert hanoi(4) == [
        (1, 2), (1, 3), (2, 3), (1, 2), (3, 1), (3, 2), (1, 2), (1, 3),
        (2, 3), (2, 1), (3, 1), (2, 3), (1, 2), (1, 3), (2, 3),
    ]


def test_default_pegs_are_one_to_three():
    assert hanoi(1) == [(1, 3)]


def test_default_end_is_three():
    assert hanoi(1, 2) == [(2, 3)]


def test_default_start_is_one():
    assert hanoi(1, end=2) == [(1, 2)]


def test_keyword_arguments():
    assert hanoi(height=2, start=3, end=1) == [(3, 2), (3, 1), (2, 1)]


@pytest.mark.parametrize("height", range(0, 11))
@pytest.mark.parametrize("start,end", PAIRS)
def test_solution_is_legal_and_solves_puzzle(height, start, end):
    pegs = simulate(height, start, hanoi(height, start, end))
    assert pegs[end] == list(range(height, 0, -1))
    assert pegs[start] == []
    assert pegs[other_peg(start, end)] == []


@pytest.mark.parametrize("height", range(0, 11))
@pytest.mark.parametrize("start,end", PAIRS)
def test_solution_is_shortest(height, start, end):
    assert len(hanoi(height, start, end)) == 2 ** height - 1


def test_returns_list_of_tuples():
    result = hanoi(3)
    assert isinstance(result, list)
    assert all(isinstance(step, tuple) and len(step) == 2 for step in result)


def test_mutating_result_does_not_affect_later_calls():
    first = hanoi(2)
    first.append((9, 9))
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_mutating_empty_result_does_not_affect_later_calls():
    first = hanoi(0)
    first.append((9, 9))
    assert hanoi(0) == []
