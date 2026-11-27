import itertools
import random

import pytest

from shortest_path_lengths import shortest_path_lengths

INF = float("inf")


def all_pairs(n):
    return list(itertools.product(range(n), repeat=2))


def assert_distances(n, edges, expected_finite):
    """Check every ordered pair; unlisted off-diagonal pairs are unreachable."""
    result = shortest_path_lengths(n, edges)
    for i, j in all_pairs(n):
        default = 0 if i == j else INF
        assert result[i, j] == expected_finite.get((i, j), default), (i, j)


def brute_force(n, edges):
    """Shortest simple path by enumeration (valid without negative cycles)."""
    expected = {}
    for i, j in all_pairs(n):
        if i == j:
            expected[i, j] = 0
            continue
        best = INF
        others = [v for v in range(n) if v not in (i, j)]
        for size in range(len(others) + 1):
            for middle in itertools.permutations(others, size):
                path = (i, *middle, j)
                total = sum(edges.get(step, INF) for step in zip(path, path[1:]))
                best = min(best, total)
        expected[i, j] = best
    return expected


def test_zero_nodes_gives_empty_mapping():
    assert dict(shortest_path_lengths(0, {})) == {}


def test_single_node():
    assert dict(shortest_path_lengths(1, {})) == {(0, 0): 0}


def test_two_nodes_without_edges():
    result = shortest_path_lengths(2, {})
    assert dict(result) == {(0, 0): 0, (0, 1): INF, (1, 0): INF, (1, 1): 0}


@pytest.mark.parametrize("n", [1, 2, 3, 6])
def test_result_contains_every_ordered_pair(n):
    result = shortest_path_lengths(n, {})
    assert set(result.keys()) == set(all_pairs(n))


@pytest.mark.parametrize("n", [2, 5])
def test_edgeless_graph_distances(n):
    assert_distances(n, {}, {})


def test_single_edge_is_directed():
    assert_distances(2, {(0, 1): 7}, {(0, 1): 7})


def test_single_edge_from_higher_to_lower_id():
    assert_distances(2, {(1, 0): 4}, {(1, 0): 4})


def test_opposite_edges_keep_separate_lengths():
    assert_distances(2, {(0, 1): 3, (1, 0): 9}, {(0, 1): 3, (1, 0): 9})


def test_two_hop_path():
    assert_distances(
        3,
        {(0, 1): 2, (1, 2): 5},
        {(0, 1): 2, (1, 2): 5, (0, 2): 7},
    )


def test_indirect_path_beats_direct_edge():
    result = shortest_path_lengths(3, {(0, 2): 10, (0, 1): 3, (1, 2): 4})
    assert result[0, 2] == 7


def test_direct_edge_beats_indirect_path():
    result = shortest_path_lengths(3, {(0, 2): 5, (0, 1): 3, (1, 2): 4})
    assert result[0, 2] == 5


@pytest.mark.parametrize("order", list(itertools.permutations(range(5))))
def test_chain_with_any_node_numbering(order):
    edges = {(a, b): 1 for a, b in zip(order, order[1:])}
    expected = {
        (order[a], order[b]): b - a
        for a in range(5)
        for b in range(a + 1, 5)
    }
    assert_distances(5, edges, expected)


@pytest.mark.parametrize("middle", [0, 1, 2])
def test_each_node_can_be_intermediate(middle):
    start, end = [v for v in range(3) if v != middle]
    result = shortest_path_lengths(3, {(start, middle): 1, (middle, end): 2})
    assert result[start, end] == 3
    assert result[end, start] == INF


def test_directed_cycle():
    n = 4
    edges = {(0, 1): 1, (1, 2): 2, (2, 3): 3, (3, 0): 4}
    expected = {
        (0, 1): 1, (0, 2): 3, (0, 3): 6,
        (1, 0): 9, (1, 2): 2, (1, 3): 5,
        (2, 0): 7, (2, 1): 8, (2, 3): 3,
        (3, 0): 4, (3, 1): 5, (3, 2): 7,
    }
    assert_distances(n, edges, expected)


def test_disconnected_components():
    assert_distances(
        4,
        {(0, 1): 1, (2, 3): 2},
        {(0, 1): 1, (2, 3): 2},
    )


def test_negative_edge_without_negative_cycle():
    assert_distances(
        3,
        {(0, 1): 5, (1, 2): -3, (0, 2): 4},
        {(0, 1): 5, (1, 2): -3, (0, 2): 2},
    )


def test_negative_total_distance():
    assert_distances(
        3,
        {(0, 1): -2, (1, 2): -3},
        {(0, 1): -2, (1, 2): -3, (0, 2): -5},
    )


def test_zero_length_cycle():
    assert_distances(
        2,
        {(0, 1): -4, (1, 0): 4},
        {(0, 1): -4, (1, 0): 4},
    )


def test_zero_length_edges():
    assert_distances(
        3,
        {(0, 1): 0, (1, 2): 0, (0, 2): 1},
        {(0, 1): 0, (1, 2): 0, (0, 2): 0},
    )


def test_zero_length_self_loop():
    assert_distances(2, {(0, 0): 0, (0, 1): 2}, {(0, 1): 2})


def test_float_lengths():
    result = shortest_path_lengths(3, {(0, 1): 0.5, (1, 2): 0.25, (0, 2): 1.5})
    assert result[0, 2] == 0.75


def test_large_lengths():
    big = 10**18
    result = shortest_path_lengths(3, {(0, 1): big, (1, 2): big})
    assert result[0, 2] == 2 * big


def test_input_is_not_modified():
    edges = {(0, 1): 1, (1, 2): 1, (0, 2): 5}
    original = dict(edges)
    shortest_path_lengths(3, edges)
    assert edges == original


def test_repeated_calls_are_independent():
    first = shortest_path_lengths(2, {(0, 1): 1})
    second = shortest_path_lengths(2, {})
    assert first[0, 1] == 1
    assert second[0, 1] == INF


@pytest.mark.parametrize("seed", range(20))
def test_random_nonnegative_graphs_match_brute_force(seed):
    rng = random.Random(seed)
    n = 6
    edges = {
        (i, j): rng.randint(0, 20)
        for i, j in all_pairs(n)
        if i != j and rng.random() < 0.4
    }
    result = shortest_path_lengths(n, edges)
    assert dict(result) == brute_force(n, edges)


@pytest.mark.parametrize("seed", range(20))
def test_random_negative_edge_graphs_match_brute_force(seed):
    rng = random.Random(1000 + seed)
    n = 6
    potential = [rng.randint(-15, 15) for _ in range(n)]
    # Reweighting nonnegative lengths by potentials cannot create negative cycles.
    edges = {
        (i, j): rng.randint(0, 10) + potential[j] - potential[i]
        for i, j in all_pairs(n)
        if i != j and rng.random() < 0.4
    }
    result = shortest_path_lengths(n, edges)
    assert dict(result) == brute_force(n, edges)
