import random

import pytest

from shortest_path_lengths import shortest_path_lengths

INF = float("inf")


def bellman_ford_all_pairs(n, edges):
    """Independent reference: Bellman-Ford from every source. Assumes no negative cycles."""
    result = {}
    for s in range(n):
        dist = [INF] * n
        dist[s] = 0
        for _ in range(max(n - 1, 0)):
            changed = False
            for (u, v), w in edges.items():
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:
                break
        for t in range(n):
            result[(s, t)] = dist[t]
    return result


def assert_matches_reference(n, edges):
    result = shortest_path_lengths(n, dict(edges))
    expected = bellman_ford_all_pairs(n, edges)
    for i in range(n):
        for j in range(n):
            assert result[(i, j)] == expected[(i, j)], (i, j)


# ---------- basic output shape ----------

def test_returns_dict_instance():
    result = shortest_path_lengths(2, {(0, 1): 1})
    assert isinstance(result, dict)


def test_zero_nodes_returns_empty_result():
    result = shortest_path_lengths(0, {})
    assert len(result) == 0


def test_one_node_no_edges_is_zero_on_diagonal():
    result = shortest_path_lengths(1, {})
    assert result[(0, 0)] == 0


def test_one_node_result_equals_exactly_diagonal():
    assert shortest_path_lengths(1, {}) == {(0, 0): 0}


# ---------- no edges ----------

@pytest.mark.parametrize("n", [2, 3, 5])
def test_no_edges_diagonal_zero_off_diagonal_inf(n):
    result = shortest_path_lengths(n, {})
    for i in range(n):
        for j in range(n):
            expected = 0 if i == j else INF
            assert result[(i, j)] == expected, (i, j)


# ---------- single and directed edges ----------

def test_single_edge_value_recorded():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert result[(0, 1)] == 7


def test_single_edge_reverse_direction_is_unreachable():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert result[(1, 0)] == INF


def test_single_edge_diagonal_stays_zero():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0


def test_edges_are_directed_not_symmetric():
    result = shortest_path_lengths(2, {(0, 1): 2, (1, 0): 9})
    assert result[(0, 1)] == 2
    assert result[(1, 0)] == 9


def test_zero_length_edge_gives_zero_distance():
    result = shortest_path_lengths(2, {(0, 1): 0})
    assert result[(0, 1)] == 0


def test_zero_weight_cycle_gives_zero_both_ways():
    result = shortest_path_lengths(2, {(0, 1): 0, (1, 0): 0})
    assert result[(0, 1)] == 0
    assert result[(1, 0)] == 0


# ---------- path composition ----------

def test_two_hop_path_sums_weights():
    result = shortest_path_lengths(3, {(0, 1): 3, (1, 2): 4})
    assert result[(0, 2)] == 7


def test_cheaper_multi_hop_beats_direct_edge():
    edges = {(0, 2): 10, (0, 1): 1, (1, 2): 1}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == 2


def test_direct_edge_beats_longer_path():
    edges = {(0, 2): 1, (0, 1): 5, (1, 2): 5}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == 1


def test_path_through_highest_index_intermediate():
    # Only path 0 -> 2 -> 1 is shorter than the direct edge.
    edges = {(0, 2): 1, (2, 1): 1, (0, 1): 10}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 1)] == 2


def test_path_through_lowest_index_intermediate():
    # Only path 1 -> 0 -> 2 is shorter than the direct edge.
    edges = {(1, 0): 1, (0, 2): 1, (1, 2): 10}
    result = shortest_path_lengths(3, edges)
    assert result[(1, 2)] == 2


def test_long_chain_distance_is_hop_count_with_unit_weights():
    n = 6
    edges = {(i, i + 1): 1 for i in range(n - 1)}
    result = shortest_path_lengths(n, edges)
    assert result[(0, n - 1)] == n - 1
    assert result[(n - 1, 0)] == INF


def test_long_chain_all_forward_pairs():
    n = 5
    edges = {(i, i + 1): 2 for i in range(n - 1)}
    result = shortest_path_lengths(n, edges)
    for i in range(n):
        for j in range(n):
            if i <= j:
                assert result[(i, j)] == 2 * (j - i), (i, j)
            else:
                assert result[(i, j)] == INF, (i, j)


# ---------- negative edges (no negative cycles) ----------

def test_negative_edge_on_path_is_used():
    edges = {(0, 1): 4, (1, 2): -2, (0, 2): 5}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == 2


def test_negative_edge_alone_recorded_exactly():
    result = shortest_path_lengths(2, {(0, 1): -3})
    assert result[(0, 1)] == -3


def test_negative_edge_without_cycle_keeps_diagonal_zero():
    # Cycle 0->1->0 has total length 1 (non-negative), so diagonal stays 0.
    edges = {(0, 1): -1, (1, 0): 2}
    result = shortest_path_lengths(2, edges)
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0
    assert result[(0, 1)] == -1
    assert result[(1, 0)] == 2


def test_all_negative_dag_path():
    edges = {(0, 1): -1, (1, 2): -1, (2, 3): -1}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 3)] == -3
    assert result[(1, 3)] == -2


# ---------- disconnected graphs ----------

def test_disconnected_components_are_unreachable():
    edges = {(0, 1): 1, (2, 3): 1}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 1)] == 1
    assert result[(2, 3)] == 1
    assert result[(0, 3)] == INF
    assert result[(3, 0)] == INF
    assert result[(1, 2)] == INF


def test_isolated_node_unreachable_from_and_to_others():
    edges = {(0, 1): 2}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == INF
    assert result[(2, 0)] == INF
    assert result[(2, 2)] == 0


# ---------- cycles ----------

def test_positive_cycle_does_not_change_diagonal():
    edges = {(0, 1): 1, (1, 2): 1, (2, 0): 1}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0
    assert result[(2, 2)] == 0


def test_positive_cycle_distances_go_around_cycle():
    edges = {(0, 1): 1, (1, 2): 1, (2, 0): 1}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == 2
    assert result[(1, 0)] == 2
    assert result[(2, 1)] == 2


# ---------- numeric types ----------

def test_float_weights_sum_exactly():
    result = shortest_path_lengths(3, {(0, 1): 0.5, (1, 2): 0.25})
    assert result[(0, 2)] == 0.75


def test_large_integer_weights():
    big = 10 ** 12
    result = shortest_path_lengths(3, {(0, 1): big, (1, 2): big})
    assert result[(0, 2)] == 2 * big


# ---------- input handling ----------

def test_input_dict_not_mutated():
    edges = {(0, 1): 3, (1, 2): -1, (2, 0): 4}
    snapshot = dict(edges)
    shortest_path_lengths(3, edges)
    assert edges == snapshot


def test_repeated_calls_are_independent():
    edges = {(0, 1): 3, (1, 2): 4}
    first = shortest_path_lengths(3, dict(edges))
    second = shortest_path_lengths(3, dict(edges))
    assert first[(0, 2)] == second[(0, 2)] == 7


# ---------- scale ----------

def test_moderate_chain_runs_quickly_and_correctly():
    n = 40
    edges = {(i, i + 1): 1 for i in range(n - 1)}
    result = shortest_path_lengths(n, edges)
    assert result[(0, n - 1)] == n - 1


# ---------- randomized agreement with reference (fixed seeds) ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_random_nonnegative_graphs_match_reference(seed):
    rng = random.Random(seed)
    n = 8
    edges = {}
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < 0.4:
                edges[(i, j)] = rng.randint(0, 20)
    assert_matches_reference(n, edges)


@pytest.mark.parametrize("seed", [10, 11, 12, 13, 14])
def test_random_dags_with_negative_edges_match_reference(seed):
    rng = random.Random(seed)
    n = 7
    edges = {}
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.5:
                edges[(i, j)] = rng.randint(-5, 20)
    assert_matches_reference(n, edges)


@pytest.mark.parametrize("seed", [20, 21, 22])
def test_random_sparse_graphs_with_zero_weights_match_reference(seed):
    rng = random.Random(seed)
    n = 6
    edges = {}
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < 0.3:
                edges[(i, j)] = rng.randint(0, 3)
    assert_matches_reference(n, edges)
