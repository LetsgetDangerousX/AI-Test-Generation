import math
import random

import pytest

from shortest_path_lengths import shortest_path_lengths

INF = float('inf')


def all_pairs(n):
    return {(i, j) for i in range(n) for j in range(n)}


def bellman_ford_all_pairs(n, length_by_edge):
    """Reference oracle: single-source Bellman-Ford from every source node.
    Only valid when the graph has no negative-length cycles."""
    expected = {}
    for s in range(n):
        dist = [INF] * n
        dist[s] = 0
        for _ in range(max(n - 1, 0)):
            changed = False
            for (u, v), w in length_by_edge.items():
                if dist[u] != INF and dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:
                break
        for v in range(n):
            expected[(s, v)] = dist[v]
    return expected


def random_nonnegative_graph(n, seed):
    rng = random.Random(seed)
    edges = {}
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < 0.4:
                edges[(i, j)] = rng.randint(0, 20)
    return edges


def random_dag_with_negative_weights(n, seed):
    # Edges only go from earlier to later in a random permutation,
    # so the graph is acyclic (hence has no negative cycles) even with negative weights.
    rng = random.Random(seed)
    order = list(range(n))
    rng.shuffle(order)
    edges = {}
    for a in range(n):
        for b in range(a + 1, n):
            if rng.random() < 0.5:
                edges[(order[a], order[b])] = rng.randint(-10, 10)
    return edges


# ---------- trivial / empty graphs ----------

def test_zero_nodes_returns_empty_mapping():
    assert shortest_path_lengths(0, {}) == {}


def test_single_node_no_edges_has_only_zero_diagonal():
    assert shortest_path_lengths(1, {}) == {(0, 0): 0}


def test_no_edges_diagonal_zero_and_off_diagonal_inf():
    result = shortest_path_lengths(3, {})
    for i in range(3):
        for j in range(3):
            if i == j:
                assert result[(i, j)] == 0
            else:
                assert math.isinf(result[(i, j)])
                assert result[(i, j)] > 0


# ---------- basic correctness ----------

def test_single_edge_forward_is_set_and_reverse_is_inf():
    result = shortest_path_lengths(2, {(0, 1): 3})
    assert result == {(0, 0): 0, (0, 1): 3, (1, 0): INF, (1, 1): 0}


def test_directed_edges_are_not_symmetric():
    result = shortest_path_lengths(2, {(0, 1): 4, (1, 0): 7})
    assert result[(0, 1)] == 4
    assert result[(1, 0)] == 7


def test_chain_sums_edge_lengths():
    result = shortest_path_lengths(4, {(0, 1): 1, (1, 2): 2, (2, 3): 4})
    assert result[(0, 2)] == 3
    assert result[(0, 3)] == 7
    assert result[(1, 3)] == 6
    assert result[(3, 0)] == INF


def test_indirect_path_beats_longer_direct_edge():
    result = shortest_path_lengths(3, {(0, 2): 10, (0, 1): 1, (1, 2): 2})
    assert result[(0, 2)] == 3


def test_direct_edge_beats_longer_indirect_path():
    result = shortest_path_lengths(3, {(0, 2): 1, (0, 1): 5, (1, 2): 5})
    assert result[(0, 2)] == 1


def test_path_through_highest_numbered_intermediate_node():
    result = shortest_path_lengths(4, {(0, 3): 100, (0, 2): 1, (2, 3): 1})
    assert result[(0, 3)] == 2


def test_path_through_lowest_numbered_intermediate_node():
    result = shortest_path_lengths(3, {(1, 2): 100, (1, 0): 1, (0, 2): 1})
    assert result[(1, 2)] == 2


def test_path_using_descending_intermediates():
    # Only route 3 -> 2 -> 1 -> 0 exists besides an expensive direct edge.
    edges = {(3, 2): 1, (2, 1): 1, (1, 0): 1, (3, 0): 50}
    result = shortest_path_lengths(4, edges)
    assert result[(3, 0)] == 3
    assert result[(3, 1)] == 2
    assert result[(2, 0)] == 2


def test_unreachable_pairs_remain_inf_when_others_are_reachable():
    result = shortest_path_lengths(3, {(0, 1): 1})
    assert result[(0, 1)] == 1
    assert math.isinf(result[(1, 0)])
    assert math.isinf(result[(2, 0)])
    assert math.isinf(result[(2, 1)])
    assert math.isinf(result[(0, 2)])
    assert math.isinf(result[(1, 2)])


def test_disconnected_components_do_not_interact():
    edges = {(0, 1): 2, (2, 3): 5}
    result = shortest_path_lengths(4, edges)
    assert math.isinf(result[(0, 3)])
    assert math.isinf(result[(2, 1)])
    assert result[(0, 1)] == 2
    assert result[(2, 3)] == 5


# ---------- zero, negative, and cycle handling ----------

def test_zero_length_edges_produce_zero_paths():
    result = shortest_path_lengths(3, {(0, 1): 0, (1, 2): 0})
    assert result[(0, 2)] == 0
    assert math.isinf(result[(2, 0)])


def test_zero_length_cycle_keeps_diagonal_zero():
    result = shortest_path_lengths(2, {(0, 1): 0, (1, 0): 0})
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0
    assert result[(0, 1)] == 0
    assert result[(1, 0)] == 0


def test_positive_cycle_does_not_change_diagonal_or_edges():
    result = shortest_path_lengths(2, {(0, 1): 2, (1, 0): 3})
    assert result == {(0, 0): 0, (0, 1): 2, (1, 0): 3, (1, 1): 0}


def test_positive_cycle_through_three_nodes_keeps_diagonal_zero():
    edges = {(0, 1): 1, (1, 2): 1, (2, 0): 1}
    result = shortest_path_lengths(3, edges)
    for i in range(3):
        assert result[(i, i)] == 0
    assert result[(0, 2)] == 2
    assert result[(2, 1)] == 2


def test_negative_edge_without_negative_cycle():
    result = shortest_path_lengths(3, {(0, 1): 5, (1, 2): -3, (0, 2): 4})
    assert result[(0, 1)] == 5
    assert result[(1, 2)] == -3
    assert result[(0, 2)] == 2


def test_negative_chain_accumulates():
    result = shortest_path_lengths(3, {(0, 1): -2, (1, 2): -3})
    assert result[(0, 2)] == -5
    assert result[(0, 1)] == -2


def test_negative_edge_with_positive_return_cycle():
    # Cycle 0 -> 1 -> 0 has total length 1 (> 0), so diagonal stays 0.
    result = shortest_path_lengths(2, {(0, 1): -1, (1, 0): 2})
    assert result == {(0, 0): 0, (0, 1): -1, (1, 0): 2, (1, 1): 0}


# ---------- numeric types ----------

def test_float_lengths_are_summed_exactly():
    result = shortest_path_lengths(3, {(0, 1): 0.5, (1, 2): 0.25, (0, 2): 1.0})
    assert result[(0, 2)] == 0.75
    assert result[(0, 1)] == 0.5


# ---------- structure of the output ----------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 8])
def test_result_contains_exactly_all_ordered_pairs(n):
    edges = {(0, n - 1): 1} if n > 1 else {}
    result = shortest_path_lengths(n, edges)
    assert set(result.keys()) == all_pairs(n)
    assert len(result) == n * n


def test_input_dict_is_not_mutated():
    edges = {(0, 1): 1, (1, 2): 2}
    snapshot = dict(edges)
    shortest_path_lengths(3, edges)
    assert edges == snapshot


def test_repeated_calls_are_independent():
    edges = {(0, 1): 1, (1, 2): 1}
    first = shortest_path_lengths(3, edges)
    second = shortest_path_lengths(3, edges)
    assert first == second
    assert first is not second


# ---------- larger boundary case ----------

def test_long_chain_distances():
    n = 40
    edges = {(i, i + 1): 1 for i in range(n - 1)}
    result = shortest_path_lengths(n, edges)
    assert result[(0, n - 1)] == n - 1
    assert result[(10, 30)] == 20
    assert math.isinf(result[(n - 1, 0)])


# ---------- error conditions ----------

def test_non_integer_node_count_raises_type_error():
    with pytest.raises(TypeError):
        shortest_path_lengths(2.5, {})


# ---------- cross-check against an independent oracle ----------

@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("n", [2, 4, 6, 8])
def test_matches_bellman_ford_on_random_nonnegative_graphs(n, seed):
    edges = random_nonnegative_graph(n, seed)
    assert shortest_path_lengths(n, edges) == bellman_ford_all_pairs(n, edges)


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("n", [3, 5, 7])
def test_matches_bellman_ford_on_random_dags_with_negative_edges(n, seed):
    edges = random_dag_with_negative_weights(n, seed)
    assert shortest_path_lengths(n, edges) == bellman_ford_all_pairs(n, edges)
