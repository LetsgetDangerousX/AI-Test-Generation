import math
import random

import pytest

from shortest_path_lengths import shortest_path_lengths


INF = math.inf


def _bellman_ford_all_pairs(n, length_by_edge):
    """Reference oracle: Bellman-Ford from every source. Assumes no negative cycles."""
    result = {}
    for s in range(n):
        dist = [INF] * n
        dist[s] = 0
        for _ in range(max(n - 1, 0)):
            changed = False
            for (u, v), w in length_by_edge.items():
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:
                break
        for t in range(n):
            result[(s, t)] = dist[t]
    return result


def _assert_matches_reference(n, edges):
    result = shortest_path_lengths(n, dict(edges))
    expected = _bellman_ford_all_pairs(n, edges)
    for pair, dist in expected.items():
        assert result[pair] == dist, f"pair {pair}: expected {dist}, got {result[pair]}"


# ---------- Edge cases and boundary values ----------

def test_zero_nodes_returns_empty_result():
    result = shortest_path_lengths(0, {})
    assert len(result) == 0
    assert dict(result) == {}


def test_single_node_distance_to_self_is_zero():
    result = shortest_path_lengths(1, {})
    assert dict(result) == {(0, 0): 0}


@pytest.mark.parametrize("n", [2, 3, 5, 8])
def test_no_edges_diagonal_zero_and_off_diagonal_infinite(n):
    result = shortest_path_lengths(n, {})
    for i in range(n):
        for j in range(n):
            expected = 0 if i == j else INF
            assert result[(i, j)] == expected, (i, j)


def test_result_has_exactly_n_squared_keys():
    n = 5
    edges = {(0, 1): 2, (1, 2): 3, (2, 4): 1, (4, 0): 7}
    result = shortest_path_lengths(n, edges)
    assert len(result) == n * n
    assert set(result.keys()) == {(i, j) for i in range(n) for j in range(n)}


def test_input_dict_is_not_mutated():
    edges = {(0, 1): 3, (1, 2): -1, (2, 0): 4}
    snapshot = dict(edges)
    shortest_path_lengths(3, edges)
    assert edges == snapshot


def test_repeated_calls_give_same_result():
    edges = {(0, 1): 2, (1, 2): 2, (2, 3): 2, (0, 3): 9}
    first = dict(shortest_path_lengths(4, edges))
    second = dict(shortest_path_lengths(4, edges))
    assert first == second


# ---------- Small hand-checked graphs ----------

def test_single_directed_edge_forward_and_reverse():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert result[(0, 1)] == 7
    assert result[(1, 0)] == INF
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0


@pytest.mark.parametrize("weight", [0, 1, 42, 0.5])
def test_direct_edge_weight_is_returned_exactly(weight):
    result = shortest_path_lengths(2, {(0, 1): weight})
    assert result[(0, 1)] == weight


def test_edges_are_directed_not_symmetric():
    result = shortest_path_lengths(3, {(0, 1): 1, (1, 2): 1})
    assert result[(0, 2)] == 2
    assert result[(2, 0)] == INF
    assert result[(2, 1)] == INF
    assert result[(1, 0)] == INF


def test_chooses_shorter_indirect_path_over_direct_edge():
    result = shortest_path_lengths(3, {(0, 1): 1, (1, 2): 1, (0, 2): 5})
    assert result[(0, 2)] == 2


def test_chooses_direct_edge_when_shorter_than_indirect():
    result = shortest_path_lengths(3, {(0, 1): 1, (1, 2): 5, (0, 2): 1})
    assert result[(0, 2)] == 1
    assert result[(0, 1)] == 1
    assert result[(1, 2)] == 5


def test_reversed_chain_requires_intermediate_nodes():
    edges = {(3, 2): 1, (2, 1): 1, (1, 0): 1}
    result = shortest_path_lengths(4, edges)
    assert result[(3, 0)] == 3
    assert result[(3, 1)] == 2
    assert result[(2, 0)] == 2
    assert result[(0, 3)] == INF


def test_unweighted_path_graph_distances():
    n = 6
    edges = {(i, i + 1): 1 for i in range(n - 1)}
    result = shortest_path_lengths(n, edges)
    for i in range(n):
        for j in range(n):
            expected = j - i if j >= i else INF
            assert result[(i, j)] == expected, (i, j)


def test_directed_cycle_distance_is_modular():
    n = 5
    edges = {(i, (i + 1) % n): 1 for i in range(n)}
    result = shortest_path_lengths(n, edges)
    for i in range(n):
        for j in range(n):
            assert result[(i, j)] == (j - i) % n, (i, j)


def test_negative_edges_without_negative_cycle():
    edges = {(0, 1): 4, (1, 2): -2, (0, 2): 3, (2, 3): 1}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 1)] == 4
    assert result[(0, 2)] == 2
    assert result[(0, 3)] == 3
    assert result[(1, 3)] == -1
    assert result[(3, 0)] == INF


def test_zero_weight_two_cycle_gives_zero_both_ways():
    result = shortest_path_lengths(2, {(0, 1): 0, (1, 0): 0})
    assert result[(0, 1)] == 0
    assert result[(1, 0)] == 0


def test_float_weights_sum_exactly():
    result = shortest_path_lengths(3, {(0, 1): 0.5, (1, 2): 0.25})
    assert result[(0, 2)] == 0.75


def test_disconnected_components_stay_infinite_across_components():
    edges = {(0, 1): 2, (2, 3): 3}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 1)] == 2
    assert result[(2, 3)] == 3
    assert result[(0, 3)] == INF
    assert result[(3, 0)] == INF
    assert result[(1, 0)] == INF


def test_outward_star_has_no_leaf_to_leaf_paths():
    n = 5
    edges = {(0, j): 1 for j in range(1, n)}
    result = shortest_path_lengths(n, edges)
    assert result[(0, 4)] == 1
    assert result[(1, 2)] == INF


def test_bidirectional_star_gives_leaf_to_leaf_distance_two():
    n = 5
    edges = {}
    for j in range(1, n):
        edges[(0, j)] = 1
        edges[(j, 0)] = 1
    result = shortest_path_lengths(n, edges)
    assert result[(1, 2)] == 2
    assert result[(3, 4)] == 2
    assert result[(2, 2)] == 0


# ---------- Cross-checks against an independent oracle ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_matches_bellman_ford_on_random_dag_with_negative_weights(seed):
    rng = random.Random(seed)
    n = 12
    edges = {}
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.4:
                edges[(i, j)] = rng.randint(-5, 10)
    _assert_matches_reference(n, edges)


@pytest.mark.parametrize("seed", [10, 11, 12, 13, 14])
def test_matches_bellman_ford_on_random_nonnegative_digraph_with_cycles(seed):
    rng = random.Random(seed)
    n = 15
    edges = {}
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < 0.3:
                edges[(i, j)] = rng.randint(0, 20)
    _assert_matches_reference(n, edges)


def test_matches_bellman_ford_on_larger_fixed_seed_graph():
    rng = random.Random(2024)
    n = 30
    edges = {}
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < 0.1:
                edges[(i, j)] = rng.randint(1, 50)
    _assert_matches_reference(n, edges)
