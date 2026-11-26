from collections import deque

import pytest

from hanoi import hanoi


PEGS = (1, 2, 3)
PAIRS = [(s, e) for s in PEGS for e in PEGS if s != e]


def simulate(height, start, end, moves):
    """Replay moves on a model of the puzzle, asserting every move is legal.

    Returns the final peg contents (bottom to top) and how many times each disk moved.
    """
    pegs = {p: [] for p in PEGS}
    pegs[start] = list(range(height, 0, -1))  # largest at bottom, smallest on top
    moved_counts = {d: 0 for d in range(1, height + 1)}
    for step in moves:
        assert isinstance(step, tuple) and len(step) == 2, f"step {step!r} is not a pair"
        a, b = step
        assert a in PEGS and b in PEGS, f"step {step!r} uses an invalid peg"
        assert a != b, f"step {step!r} moves to the same peg"
        assert pegs[a], f"step {step!r} moves from an empty peg"
        disk = pegs[a][-1]
        assert not pegs[b] or pegs[b][-1] > disk, (
            f"step {step!r} places disk {disk} on a smaller disk"
        )
        pegs[a].pop()
        pegs[b].append(disk)
        moved_counts[disk] += 1
    return pegs, moved_counts


def assert_solves(height, start, end, moves):
    pegs, counts = simulate(height, start, end, moves)
    assert pegs[end] == list(range(height, 0, -1)), "stack not fully moved to end peg"
    for p in PEGS:
        if p != end:
            assert pegs[p] == [], f"peg {p} should be empty at the end"
    return counts


def optimal_length_bfs(height, start, end):
    """Independent shortest-path search over puzzle states, used as a reference."""
    init = tuple(tuple(range(height, 0, -1)) if p == start else () for p in PEGS)
    goal = tuple(tuple(range(height, 0, -1)) if p == end else () for p in PEGS)
    dist = {init: 0}
    queue = deque([init])
    while queue:
        state = queue.popleft()
        if state == goal:
            return dist[state]
        for a in range(3):
            if not state[a]:
                continue
            disk = state[a][-1]
            for b in range(3):
                if a == b:
                    continue
                if state[b] and state[b][-1] < disk:
                    continue
                new = list(state)
                new[a] = state[a][:-1]
                new[b] = state[b] + (disk,)
                new = tuple(new)
                if new not in dist:
                    dist[new] = dist[state] + 1
                    queue.append(new)
    raise AssertionError("goal state unreachable in BFS")


# ---------------------------------------------------------------------------
# Height 0 and height 1
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("start", PEGS)
@pytest.mark.parametrize("end", PEGS)
def test_height_zero_returns_empty_list(start, end):
    assert hanoi(0, start, end) == []


@pytest.mark.parametrize(
    "start, end, expected",
    [
        (1, 3, [(1, 3)]),
        (1, 2, [(1, 2)]),
        (2, 3, [(2, 3)]),
        (3, 1, [(3, 1)]),
        (2, 1, [(2, 1)]),
        (3, 2, [(3, 2)]),
    ],
)
def test_height_one_is_single_direct_move(start, end, expected):
    assert hanoi(1, start, end) == expected


# ---------------------------------------------------------------------------
# Exact sequences for small heights
# ---------------------------------------------------------------------------

def test_height_two_default_pegs_exact():
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_height_two_start1_end2_exact():
    assert hanoi(2, 1, 2) == [(1, 3), (1, 2), (3, 2)]


def test_height_three_default_pegs_exact():
    assert hanoi(3) == [
        (1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3),
    ]


def test_height_three_start3_end1_exact():
    assert hanoi(3, 3, 1) == [
        (3, 1), (3, 2), (1, 2), (3, 1), (2, 3), (2, 1), (3, 1),
    ]


# ---------------------------------------------------------------------------
# Default arguments
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("height", range(0, 7))
def test_default_arguments_match_explicit_1_to_3(height):
    assert hanoi(height) == hanoi(height, 1, 3)


def test_default_start_only_argument_is_not_silently_changed():
    assert hanoi(3, 2) == hanoi(3, 2, 3)


# ---------------------------------------------------------------------------
# Return type and element type
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("height", range(0, 5))
def test_returns_list_of_int_pairs(height):
    result = hanoi(height, 1, 3)
    assert isinstance(result, list)
    for step in result:
        assert isinstance(step, tuple)
        assert len(step) == 2
        assert all(isinstance(x, int) for x in step)
        assert all(x in PEGS for x in step)


def test_each_call_returns_fresh_list():
    first = hanoi(3)
    first.append((9, 9))
    first.clear()
    assert hanoi(3) == [(1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3)]


# ---------------------------------------------------------------------------
# Move count
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("height", range(0, 13))
def test_move_count_is_two_to_the_height_minus_one(height):
    assert len(hanoi(height, 1, 3)) == 2 ** height - 1


@pytest.mark.parametrize("start, end", PAIRS)
@pytest.mark.parametrize("height", [1, 4, 8])
def test_move_count_independent_of_pegs(start, end, height):
    assert len(hanoi(height, start, end)) == 2 ** height - 1


# ---------------------------------------------------------------------------
# Legality and completion of every solution
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("start, end", PAIRS)
@pytest.mark.parametrize("height", range(1, 8))
def test_every_solution_is_legal_and_completes(start, end, height):
    assert_solves(height, start, end, hanoi(height, start, end))


@pytest.mark.parametrize("start, end", PAIRS)
def test_height_zero_leaves_no_moves_and_stack_already_solved(start, end):
    assert hanoi(0, start, end) == []


# ---------------------------------------------------------------------------
# Optimality
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("start, end", PAIRS)
@pytest.mark.parametrize("height", range(1, 5))
def test_length_matches_bfs_shortest_path(start, end, height):
    assert len(hanoi(height, start, end)) == optimal_length_bfs(height, start, end)


@pytest.mark.parametrize("start, end", PAIRS)
@pytest.mark.parametrize("height", range(1, 9))
def test_no_immediately_reversed_moves(start, end, height):
    # A move followed by its exact reverse wastes two steps, so an optimal solution never has one.
    moves = hanoi(height, start, end)
    for first, second in zip(moves, moves[1:]):
        assert second != (first[1], first[0]), f"reversed pair at {first}, {second}"


# ---------------------------------------------------------------------------
# Recursive structure of the optimal solution
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("start, end", PAIRS)
@pytest.mark.parametrize("height", range(1, 9))
def test_largest_disk_moves_exactly_once_from_start_to_end(start, end, height):
    moves = hanoi(height, start, end)
    counts = assert_solves(height, start, end, moves)
    assert counts[height] == 1


@pytest.mark.parametrize("start, end", PAIRS)
@pytest.mark.parametrize("height", range(1, 9))
def test_largest_disk_move_is_the_middle_step(start, end, height):
    moves = hanoi(height, start, end)
    assert moves[2 ** (height - 1) - 1] == (start, end)


@pytest.mark.parametrize("start, end", PAIRS)
@pytest.mark.parametrize("height", range(2, 9))
def test_each_disk_moves_correct_number_of_times(start, end, height):
    # In an optimal solution, disk d moves 2^(height - d) times.
    counts = assert_solves(height, start, end, hanoi(height, start, end))
    for d in range(1, height + 1):
        assert counts[d] == 2 ** (height - d), f"disk {d} moved {counts[d]} times"


@pytest.mark.parametrize("start, end", PAIRS)
@pytest.mark.parametrize("height", range(2, 8))
def test_top_half_solves_subproblem_to_helper_peg(start, end, height):
    helper = ({1, 2, 3} - {start, end}).pop()
    moves = hanoi(height, start, end)
    half = 2 ** (height - 1) - 1
    assert moves[:half] == hanoi(height - 1, start, helper)
    assert moves[half + 1:] == hanoi(height - 1, helper, end)


# ---------------------------------------------------------------------------
# Symmetry and consistency
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("height", range(1, 7))
def test_reversing_solution_moves_stack_back(height):
    # Reversing an optimal solution and swapping each pair's endpoints solves the reverse problem.
    forward = hanoi(height, 1, 3)
    reverse_problem = [(b, a) for (a, b) in reversed(forward)]
    assert_solves(height, 3, 1, reverse_problem)


@pytest.mark.parametrize("height", range(1, 7))
def test_solution_is_deterministic_across_calls(height):
    assert hanoi(height, 2, 1) == hanoi(height, 2, 1)
