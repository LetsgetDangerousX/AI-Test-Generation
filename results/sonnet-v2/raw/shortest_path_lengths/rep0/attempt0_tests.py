import itertools
import random

import pytest

from shortest_path_lengths import shortest_path_lengths

INF = float("inf")


def all_pairs(n):
    return {(i, j) for i in range(n) for j in range(n)}


def expected_table(n, finite):
    table = {pair: INF for pair in all_pairs(n)}
    table.update({(i, i): 0 for i in range(n)})
    table.update(finite)
    return table


def brute_force(n, edges):
    """Minimum over all simple paths (valid without negative cycles)."""
    table = expected_table(n, {})
    for i, j in itertools.permutations(range(n), 2):
        others = [v for v in range(n) if v not in (i, j)]
        for size in range(len(others) + 1):
            for middle in itertools.permutations(others, size):
                path = (i,) + middle + (j,)
                steps = list(zip(path, path[1:]))
                if all(step in edges for step in steps):
                    length = sum(edges[step] for step in steps)
                    table[i, j] = min(table[i, j], length)
    return table


def test_zero_nodes_gives_empty_result():
    assert dict(shortest_path_lengths(0, {})) == {}


def test_single_node():
    assert dict(shortest_path_lengths(1, {})) == {(0, 0): 0}


@pytest.mark.parametrize("n", [2, 3, 6])
def test_no_edges(n):
    assert dict(shortest_path_lengths(n, {})) == expected_table(n, {})


def test_single_edge_is_directed():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert dict(result) == {(0, 0): 0, (0, 1): 7, (1, 0): INF, (1, 1): 0}


def test_edge_from_higher_to_lower_id():
    result = shortest_path_lengths(2, {(1, 0): 4})
    assert dict(result) == {(0, 0): 0, (0, 1): INF, (1, 0): 4, (1, 1): 0}


def test_opposite_edges_keep_own_lengths():
    result = shortest_path_lengths(2, {(0, 1): 3, (1, 0): 9})
    assert dict(result) == {(0, 0): 0, (0, 1): 3, (1, 0): 9, (1, 1): 0}


def test_two_step_path():
    result = shortest_path_lengths(3, {(0, 1): 2, (1, 2): 5})
    assert dict(result) == expected_table(
        3, {(0, 1): 2, (1, 2): 5, (0, 2): 7}
    )


def test_indirect_path_beats_direct_edge():
    result = shortest_path_lengths(3, {(0, 2): 10, (0, 1): 3, (1, 2): 4})
    assert result[0, 2] == 7


def test_direct_edge_beats_indirect_path():
    result = shortest_path_lengths(3, {(0, 2): 6, (0, 1): 3, (1, 2): 4})
    assert result[0, 2] == 6


@pytest.mark.parametrize("order", list(itertools.permutations(range(5))))
def test_chain_in_any_node_order(order):
    weights = [1, 2, 4, 8]
    edges = {(order[a], order[a + 1]): weights[a] for a in range(4)}
    finite = {
        (order[a], order[b]): sum(weights[a:b])
        for a in range(5)
        for b in range(a + 1, 5)
    }
    result = shortest_path_lengths(5, edges)
    assert dict(result) == expected_table(5, finite)


def test_directed_cycle():
    n = 5
    edges = {(i, (i + 1) % n): 1 for i in range(n)}
    result = shortest_path_lengths(n, edges)
    assert dict(result) == {(i, j): (j - i) % n for i, j in all_pairs(n)}


def test_disconnected_components():
    result = shortest_path_lengths(4, {(0, 1): 1, (2, 3): 2})
    assert dict(result) == expected_table(4, {(0, 1): 1, (2, 3): 2})


def test_negative_edge_shortens_path():
    edges = {(0, 1): 5, (1, 2): -3, (0, 2): 4}
    result = shortest_path_lengths(3, edges)
    assert dict(result) == expected_table(
        3, {(0, 1): 5, (1, 2): -3, (0, 2): 2}
    )


def test_all_negative_acyclic_path():
    result = shortest_path_lengths(3, {(0, 1): -2, (1, 2): -3})
    assert result[0, 2] == -5
    assert result[2, 0] == INF


def test_zero_length_edges_and_cycle():
    result = shortest_path_lengths(3, {(0, 1): 0, (1, 0): 0, (1, 2): 0})
    assert dict(result) == expected_table(
        3, {(0, 1): 0, (1, 0): 0, (0, 2): 0, (1, 2): 0}
    )


def test_float_lengths():
    result = shortest_path_lengths(3, {(0, 1): 0.5, (1, 2): 0.25})
    assert result[0, 2] == 0.75


def test_zero_self_loop():
    result = shortest_path_lengths(2, {(0, 0): 0, (0, 1): 2})
    assert dict(result) == expected_table(2, {(0, 1): 2})


def test_result_contains_every_ordered_pair():
    result = shortest_path_lengths(4, {(0, 1): 1})
    assert set(result) == all_pairs(4)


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


@pytest.mark.parametrize("seed", range(40))
def test_matches_brute_force_on_seeded_graphs(seed):
    rng = random.Random(seed)
    n = rng.randint(2, 6)
    # Potentials allow negative edges while ruling out negative cycles.
    potential = [rng.randint(-10, 10) for _ in range(n)]
    edges = {
        (u, v): rng.randint(0, 20) + potential[u] - potential[v]
        for u, v in itertools.permutations(range(n), 2)
        if rng.random() < 0.5
    }
    result = shortest_path_lengths(n, edges)
    assert dict(result) == brute_force(n, edges)
