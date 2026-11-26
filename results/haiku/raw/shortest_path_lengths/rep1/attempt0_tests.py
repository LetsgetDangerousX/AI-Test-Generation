import copy
import math
import random
from collections.abc import Mapping

import pytest

from shortest_path_lengths import shortest_path_lengths

INF = float("inf")


def all_pairs(n):
    return [(i, j) for i in range(n) for j in range(n)]


def reference_all_pairs(n, edges):
    """Bellman-Ford from every source. Only valid when there are no negative cycles."""
    expected = {}
    for s in range(n):
        dist = [INF] * n
        dist[s] = 0
        for _ in range(n - 1):
            for (u, v), w in edges.items():
                if 0 <= u < n and 0 <= v < n and dist[u] != INF and dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
        for t in range(n):
            expected[(s, t)] = dist[t]
    return expected


def make_graph(n, seed, density, nonnegative_with_cycles):
    """Deterministic random graph on nodes 0..n-1.

    nonnegative_with_cycles=True: all weights >= 0, back edges allowed (cycles exist).
    nonnegative_with_cycles=False: forward edges only (a DAG), weights may be negative.
    Either way there are no negative cycles.
    """
    rng = random.Random(seed)
    edges = {}
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if i < j:
                if rng.random() < density:
                    if nonnegative_with_cycles:
                        edges[(i, j)] = rng.randint(0, 10)
                    else:
                        edges[(i, j)] = rng.randint(-5, 10)
            elif nonnegative_with_cycles and rng.random() < density:
                edges[(i, j)] = rng.randint(1, 10)
    return edges


# ---------------------------------------------------------------- trivial sizes

def test_zero_nodes_returns_empty_result():
    assert dict(shortest_path_lengths(0, {})) == {}


def test_single_node_no_edges_is_zero_diagonal():
    assert dict(shortest_path_lengths(1, {})) == {(0, 0): 0}


@pytest.mark.parametrize("n", [1, 2, 3, 4, 6])
def test_no_edges_diagonal_is_zero(n):
    result = shortest_path_lengths(n, {})
    for i in range(n):
        assert result[(i, i)] == 0


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_no_edges_off_diagonal_is_infinity(n):
    result = shortest_path_lengths(n, {})
    for i in range(n):
        for j in range(n):
            if i != j:
                assert result[(i, j)] == INF


def test_no_edges_matches_exact_dict_for_two_nodes():
    assert dict(shortest_path_lengths(2, {})) == {(0, 0): 0, (0, 1): INF, (1, 0): INF, (1, 1): 0}


# ---------------------------------------------------------------- direct edges

def test_single_edge_length_is_exact():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert result[(0, 1)] == 7
    assert dict(result) == {(0, 0): 0, (0, 1): 7, (1, 0): INF, (1, 1): 0}


def test_edge_direction_is_respected_forward():
    result = shortest_path_lengths(2, {(0, 1): 4})
    assert result[(0, 1)] == 4
    assert result[(1, 0)] == INF


def test_edge_direction_is_respected_backward():
    result = shortest_path_lengths(2, {(1, 0): 4})
    assert result[(1, 0)] == 4
    assert result[(0, 1)] == INF


def test_direct_edge_kept_when_it_is_shortest():
    result = shortest_path_lengths(3, {(0, 2): 3, (0, 1): 5, (1, 2): 5})
    assert result[(0, 2)] == 3


def test_two_hop_path_is_summed():
    result = shortest_path_lengths(3, {(0, 1): 2, (1, 2): 3})
    assert result[(0, 2)] == 5


def test_shorter_indirect_path_beats_longer_direct_edge():
    result = shortest_path_lengths(3, {(0, 2): 10, (0, 1): 2, (1, 2): 3})
    assert result[(0, 2)] == 5


# ---------------------------------------------------------------- intermediate node boundaries

def test_last_index_node_used_as_intermediate():
    # The only short route 0 -> 1 goes through node n-1 = 3.
    result = shortest_path_lengths(4, {(0, 3): 1, (3, 1): 1, (0, 1): 10})
    assert result[(0, 1)] == 2


def test_node_zero_used_as_intermediate():
    # The only short route 1 -> 2 goes through node 0.
    result = shortest_path_lengths(3, {(1, 0): 1, (0, 2): 1, (1, 2): 10})
    assert result[(1, 2)] == 2


def test_chain_in_reverse_index_order_full_result():
    edges = {(3, 2): 1, (2, 1): 1, (1, 0): 1}
    expected = {
        (0, 0): 0, (1, 1): 0, (2, 2): 0, (3, 3): 0,
        (1, 0): 1, (2, 1): 1, (2, 0): 2, (3, 2): 1, (3, 1): 2, (3, 0): 3,
        (0, 1): INF, (0, 2): INF, (0, 3): INF,
        (1, 2): INF, (1, 3): INF, (2, 3): INF,
    }
    assert dict(shortest_path_lengths(4, edges)) == expected


def test_long_forward_chain_endpoints():
    n = 30
    edges = {(i, i + 1): 1 for i in range(n - 1)}
    result = shortest_path_lengths(n, edges)
    assert result[(0, n - 1)] == n - 1
    assert result[(5, 12)] == 7
    assert result[(n - 1, 0)] == INF


def test_cycle_distances_wrap_around():
    edges = {(0, 1): 1, (1, 2): 1, (2, 0): 1}
    result = shortest_path_lengths(3, edges)
    assert result[(1, 0)] == 2
    assert result[(2, 1)] == 2
    assert result[(0, 0)] == 0


# ---------------------------------------------------------------- negative and zero weights

def test_negative_edge_gives_shorter_path():
    result = shortest_path_lengths(3, {(0, 1): 4, (1, 2): -3, (0, 2): 2})
    assert result[(0, 2)] == 1
    assert result[(0, 1)] == 4
    assert result[(1, 2)] == -3


def test_negative_edge_with_positive_cycle_keeps_zero_diagonal():
    result = shortest_path_lengths(2, {(0, 1): -1, (1, 0): 3})
    assert result[(0, 1)] == -1
    assert result[(1, 0)] == 3
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0


def test_chain_of_negative_edges():
    edges = {(0, 1): -2, (1, 2): -2, (2, 3): -2}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 3)] == -6
    assert result[(1, 3)] == -4


def test_zero_weight_edges_give_zero_paths():
    result = shortest_path_lengths(3, {(0, 1): 0, (1, 2): 0})
    assert result[(0, 2)] == 0
    assert result[(0, 1)] == 0


def test_zero_weight_edge_does_not_make_unreachable_reachable():
    result = shortest_path_lengths(2, {(0, 1): 0})
    assert result[(1, 0)] == INF


# ---------------------------------------------------------------- numeric types

def test_float_weights_with_approx():
    result = shortest_path_lengths(3, {(0, 1): 0.1, (1, 2): 0.2})
    assert result[(0, 2)] == pytest.approx(0.3)


def test_exact_float_weights():
    result = shortest_path_lengths(3, {(0, 1): 0.5, (1, 2): 0.25})
    assert result[(0, 2)] == 0.75


def test_large_integer_weights_are_exact():
    big = 10 ** 15
    result = shortest_path_lengths(3, {(0, 1): big, (1, 2): big + 1})
    assert result[(0, 2)] == 2 * big + 1


# ---------------------------------------------------------------- unreachable pairs

def test_disconnected_components_are_infinite():
    result = shortest_path_lengths(4, {(0, 1): 1, (2, 3): 1})
    assert result[(0, 3)] == INF
    assert result[(2, 1)] == INF
    assert result[(0, 1)] == 1
    assert result[(2, 3)] == 1


def test_unreachable_is_infinity_not_large_finite():
    result = shortest_path_lengths(3, {(0, 1): 1})
    assert math.isinf(result[(2, 0)])
    assert result[(2, 0)] > 10 ** 300


def test_absent_pair_lookup_returns_infinity():
    result = shortest_path_lengths(2, {})
    assert result[(0, 1)] == INF


# ---------------------------------------------------------------- input and output contract

def test_input_dict_is_not_mutated():
    edges = {(0, 1): 2, (1, 2): 3, (2, 0): -1}
    snapshot = copy.deepcopy(edges)
    shortest_path_lengths(3, edges)
    assert edges == snapshot


def test_repeated_calls_are_deterministic():
    edges = {(0, 1): 2, (1, 2): 3, (0, 2): 9}
    first = dict(shortest_path_lengths(3, edges))
    second = dict(shortest_path_lengths(3, edges))
    assert first == second


def test_independent_calls_do_not_share_state():
    shortest_path_lengths(3, {(0, 1): 1, (1, 2): 1})
    result = shortest_path_lengths(3, {})
    assert result[(0, 2)] == INF
    assert result[(0, 0)] == 0


def test_result_is_a_mapping():
    result = shortest_path_lengths(2, {(0, 1): 1})
    assert isinstance(result, Mapping)


@pytest.mark.parametrize("n", [1, 2, 3, 5])
def test_all_ordered_pairs_are_present(n):
    edges = {(0, n - 1): 1} if n > 1 else {}
    result = shortest_path_lengths(n, edges)
    assert set(dict(result).keys()) >= set(all_pairs(n))
    assert len(all_pairs(n)) == n * n


# ---------------------------------------------------------------- reference comparisons

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_random_dag_with_negative_weights_matches_reference(seed):
    n = 7
    edges = make_graph(n, seed, density=0.4, nonnegative_with_cycles=False)
    assert dict(shortest_path_lengths(n, edges)) == reference_all_pairs(n, edges)


@pytest.mark.parametrize("seed", [10, 11, 12, 13, 14])
def test_random_graph_with_cycles_matches_reference(seed):
    n = 7
    edges = make_graph(n, seed, density=0.35, nonnegative_with_cycles=True)
    assert dict(shortest_path_lengths(n, edges)) == reference_all_pairs(n, edges)


def test_dense_graph_with_cycles_matches_reference():
    n = 12
    edges = make_graph(n, seed=99, density=0.7, nonnegative_with_cycles=True)
    assert dict(shortest_path_lengths(n, edges)) == reference_all_pairs(n, edges)


def test_sparse_graph_matches_reference():
    n = 10
    edges = make_graph(n, seed=7, density=0.1, nonnegative_with_cycles=True)
    assert dict(shortest_path_lengths(n, edges)) == reference_all_pairs(n, edges)
