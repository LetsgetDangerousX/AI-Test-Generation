import itertools
import random

import pytest

from shortest_path_lengths import shortest_path_lengths

INF = float("inf")


def all_pairs(n):
    return [(i, j) for i in range(n) for j in range(n)]


def expected_table(n, finite):
    """Full expected table: zero diagonal, given distances, infinity elsewhere."""
    table = {pair: INF for pair in all_pairs(n)}
    table.update({(i, i): 0 for i in range(n)})
    table.update(finite)
    return table


def brute_force(n, edges):
    """Shortest distances by enumerating every simple path."""
    table = expected_table(n, {})
    for src, dst in itertools.permutations(range(n), 2):
        others = [v for v in range(n) if v not in (src, dst)]
        for size in range(len(others) + 1):
            for middle in itertools.permutations(others, size):
                path = (src,) + middle + (dst,)
                steps = list(zip(path, path[1:]))
                if all(step in edges for step in steps):
                    total = sum(edges[step] for step in steps)
                    table[src, dst] = min(table[src, dst], total)
    return table


def test_zero_nodes_gives_empty_result():
    assert shortest_path_lengths(0, {}) == {}


def test_single_node():
    assert shortest_path_lengths(1, {}) == {(0, 0): 0}


def test_result_is_a_dict():
    assert isinstance(shortest_path_lengths(2, {(0, 1): 1}), dict)


@pytest.mark.parametrize("n", [1, 2, 3, 6])
def test_no_edges(n):
    assert shortest_path_lengths(n, {}) == expected_table(n, {})


@pytest.mark.parametrize("n", [1, 2, 5])
def test_every_ordered_pair_is_present(n):
    result = shortest_path_lengths(n, {})
    assert set(result.keys()) == set(all_pairs(n))


def test_single_edge_is_directed():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert result == {(0, 0): 0, (0, 1): 7, (1, 0): INF, (1, 1): 0}


def test_single_edge_from_higher_to_lower_id():
    result = shortest_path_lengths(2, {(1, 0): 4})
    assert result == {(0, 0): 0, (0, 1): INF, (1, 0): 4, (1, 1): 0}


def test_opposite_edges_keep_their_own_lengths():
    result = shortest_path_lengths(2, {(0, 1): 3, (1, 0): 8})
    assert result == {(0, 0): 0, (0, 1): 3, (1, 0): 8, (1, 1): 0}


def test_indirect_path_beats_direct_edge():
    edges = {(0, 2): 10, (0, 1): 2, (1, 2): 3}
    result = shortest_path_lengths(3, edges)
    assert result == expected_table(3, {(0, 1): 2, (1, 2): 3, (0, 2): 5})


def test_direct_edge_beats_indirect_path():
    edges = {(0, 2): 4, (0, 1): 2, (1, 2): 3}
    result = shortest_path_lengths(3, edges)
    assert result[0, 2] == 4


@pytest.mark.parametrize("order", list(itertools.permutations(range(5))))
def test_chain_in_every_node_order(order):
    edges = {(order[a], order[a + 1]): a + 1 for a in range(4)}
    finite = {
        (order[a], order[b]): sum(range(a + 1, b + 1))
        for a in range(5)
        for b in range(a + 1, 5)
    }
    assert shortest_path_lengths(5, edges) == expected_table(5, finite)


def test_highest_id_node_used_as_intermediate():
    edges = {(0, 3): 1, (3, 1): 1, (0, 1): 9}
    assert shortest_path_lengths(4, edges)[0, 1] == 2


def test_cycle_distances():
    edges = {(0, 1): 1, (1, 2): 2, (2, 0): 3}
    assert shortest_path_lengths(3, edges) == {
        (0, 0): 0, (0, 1): 1, (0, 2): 3,
        (1, 0): 5, (1, 1): 0, (1, 2): 2,
        (2, 0): 3, (2, 1): 4, (2, 2): 0,
    }


def test_disconnected_components():
    edges = {(0, 1): 1, (2, 3): 2}
    result = shortest_path_lengths(4, edges)
    assert result == expected_table(4, edges)


def test_negative_edge_without_negative_cycle():
    edges = {(0, 1): 5, (0, 2): 8, (2, 1): -6}
    result = shortest_path_lengths(3, edges)
    assert result == expected_table(3, {(0, 1): 2, (0, 2): 8, (2, 1): -6})


def test_negative_path_length():
    edges = {(0, 1): -2, (1, 2): -3}
    result = shortest_path_lengths(3, edges)
    assert result == expected_table(3, {(0, 1): -2, (1, 2): -3, (0, 2): -5})


def test_zero_length_cycle():
    edges = {(0, 1): 2, (1, 0): -2}
    result = shortest_path_lengths(2, edges)
    assert result == {(0, 0): 0, (0, 1): 2, (1, 0): -2, (1, 1): 0}


def test_zero_length_edges():
    edges = {(0, 1): 0, (1, 2): 0, (0, 2): 5}
    result = shortest_path_lengths(3, edges)
    assert result == expected_table(3, {(0, 1): 0, (1, 2): 0, (0, 2): 0})


def test_float_lengths():
    edges = {(0, 1): 0.5, (1, 2): 0.25, (0, 2): 1.0}
    assert shortest_path_lengths(3, edges)[0, 2] == 0.75


def test_large_lengths():
    big = 10**18
    result = shortest_path_lengths(3, {(0, 1): big, (1, 2): big})
    assert result[0, 2] == 2 * big


def test_zero_length_self_loop():
    result = shortest_path_lengths(2, {(0, 0): 0, (0, 1): 3})
    assert result == expected_table(2, {(0, 1): 3})


def test_input_is_not_mutated():
    edges = {(0, 1): 1, (1, 2): 1, (0, 2): 5}
    original = dict(edges)
    shortest_path_lengths(3, edges)
    assert edges == original


def test_repeated_calls_are_independent():
    first = shortest_path_lengths(2, {(0, 1): 1})
    second = shortest_path_lengths(2, {})
    assert first[0, 1] == 1
    assert second[0, 1] == INF


@pytest.mark.parametrize("seed", range(30))
def test_random_graph_matches_brute_force(seed):
    rng = random.Random(seed)
    n = rng.randint(2, 6)
    edges = {
        (i, j): rng.randint(0, 20)
        for i, j in itertools.permutations(range(n), 2)
        if rng.random() < 0.45
    }
    assert shortest_path_lengths(n, edges) == brute_force(n, edges)


@pytest.mark.parametrize("seed", range(30))
def test_random_graph_with_negative_edges_matches_brute_force(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(2, 6)
    potential = [rng.randint(-15, 15) for _ in range(n)]
    # Reweighting non-negative lengths by potentials cannot create negative cycles.
    edges = {
        (i, j): rng.randint(0, 10) + potential[i] - potential[j]
        for i, j in itertools.permutations(range(n), 2)
        if rng.random() < 0.5
    }
    assert shortest_path_lengths(n, edges) == brute_force(n, edges)


@pytest.mark.parametrize("bad_n", [None, 2.5, "3"])
def test_non_integer_node_count_raises(bad_n):
    with pytest.raises(TypeError):
        shortest_path_lengths(bad_n, {})


def test_missing_edge_mapping_raises():
    with pytest.raises(TypeError):
        shortest_path_lengths(2, None)
