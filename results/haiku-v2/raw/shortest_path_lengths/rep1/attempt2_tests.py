import math
import random
from collections import deque

import pytest

from shortest_path_lengths import shortest_path_lengths

INF = float("inf")


def bellman_ford_all_pairs(n, length_by_edge):
    """Independent reference: Bellman-Ford from every source.

    Only valid for graphs without self-loops and without negative cycles.
    """
    result = {}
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
        for t in range(n):
            result[(s, t)] = dist[t]
    return result


def assert_matches_reference(n, edges):
    result = shortest_path_lengths(n, edges)
    expected = bellman_ford_all_pairs(n, edges)
    for i in range(n):
        for j in range(n):
            assert result[(i, j)] == expected[(i, j)], (i, j)


def reachable_pairs(n, edges):
    """BFS reference for reachability (including each node to itself)."""
    adj = {i: [] for i in range(n)}
    for (u, v) in edges:
        adj[u].append(v)
    pairs = set()
    for s in range(n):
        seen = {s}
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
        for t in seen:
            pairs.add((s, t))
    return pairs


def random_graph(rng, n, density, low, high, dag=False):
    edges = {}
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if dag and i >= j:
                continue
            if rng.random() < density:
                edges[(i, j)] = rng.randint(low, high)
    return edges


# ---------------------------------------------------------------- basics


def test_zero_nodes_no_edges_returns_empty():
    assert dict(shortest_path_lengths(0, {})) == {}


def test_result_is_dict_like():
    result = shortest_path_lengths(2, {(0, 1): 1})
    assert isinstance(result, dict)


def test_single_node_no_edges_diagonal_is_zero():
    result = shortest_path_lengths(1, {})
    assert result[(0, 0)] == 0


def test_no_edges_diagonal_zero_offdiagonal_inf():
    n = 3
    result = shortest_path_lengths(n, {})
    for i in range(n):
        for j in range(n):
            expected = 0 if i == j else INF
            assert result[(i, j)] == expected, (i, j)


def test_single_edge_forward_direction():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert result[(0, 1)] == 7


def test_single_edge_reverse_is_unreachable():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert result[(1, 0)] == INF


def test_single_edge_diagonal_stays_zero():
    result = shortest_path_lengths(2, {(0, 1): 7})
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0


def test_directed_asymmetry():
    result = shortest_path_lengths(2, {(0, 1): 2, (1, 0): 9})
    assert result[(0, 1)] == 2
    assert result[(1, 0)] == 9


def test_result_contains_all_ordered_pairs():
    n = 4
    result = shortest_path_lengths(n, {(0, 1): 1})
    expected_keys = {(i, j) for i in range(n) for j in range(n)}
    assert expected_keys <= set(result.keys())


@pytest.mark.parametrize("n", [1, 2, 3, 4, 7])
def test_result_has_exactly_n_squared_keys(n):
    edges = {(0, n - 1): 1} if n > 1 else {}
    result = shortest_path_lengths(n, edges)
    assert len(result) == n * n


def test_unreachable_value_is_float_infinity():
    result = shortest_path_lengths(2, {})
    assert isinstance(result[(0, 1)], float)
    assert math.isinf(result[(0, 1)]) and result[(0, 1)] > 0


def test_infinite_weight_edge_stays_infinite():
    result = shortest_path_lengths(2, {(0, 1): INF})
    assert result[(0, 1)] == INF
    assert result[(1, 0)] == INF
    assert result[(0, 0)] == 0


# ---------------------------------------------------------- path selection


def test_indirect_path_shorter_than_direct_edge():
    edges = {(0, 1): 1, (1, 2): 1, (0, 2): 10}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == 2


def test_direct_edge_shorter_than_indirect_path():
    edges = {(0, 1): 1, (1, 2): 1, (0, 2): 1}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == 1


def test_diamond_picks_cheaper_branch():
    # 0->1->3 costs 2+2=4, 0->2->3 costs 1+5=6
    edges = {(0, 1): 2, (1, 3): 2, (0, 2): 1, (2, 3): 5}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 3)] == 4


def test_diamond_picks_other_branch_when_cheaper():
    # 0->1->3 costs 9+9=18, 0->2->3 costs 3+4=7
    edges = {(0, 1): 9, (1, 3): 9, (0, 2): 3, (2, 3): 4}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 3)] == 7


def test_path_requires_intermediate_node_with_highest_id():
    # Only route 0->2 goes through node 3 (the highest id)
    edges = {(0, 3): 1, (3, 2): 1}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 2)] == 2


def test_path_through_lowest_intermediate_node():
    edges = {(0, 1): 1, (1, 3): 1}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 3)] == 2


def test_path_visiting_intermediates_in_descending_id_order():
    # 0 -> 4 -> 3 -> 2 -> 1 is the only route to node 1
    edges = {(0, 4): 1, (4, 3): 1, (3, 2): 1, (2, 1): 1}
    result = shortest_path_lengths(5, edges)
    assert result[(0, 1)] == 4
    assert result[(0, 2)] == 3
    assert result[(4, 1)] == 3


def test_path_visiting_intermediates_in_mixed_id_order():
    # 0 -> 2 -> 4 -> 1 -> 3 (weights 1 each)
    edges = {(0, 2): 1, (2, 4): 1, (4, 1): 1, (1, 3): 1}
    result = shortest_path_lengths(5, edges)
    assert result[(0, 3)] == 4
    assert result[(2, 3)] == 3
    assert result[(0, 1)] == 3


def test_equal_length_alternative_paths_give_same_value():
    edges = {(0, 1): 2, (1, 3): 2, (0, 2): 2, (2, 3): 2}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 3)] == 4


@pytest.mark.parametrize("n", [2, 3, 5, 8, 12])
def test_chain_distance_equals_number_of_hops(n):
    edges = {(i, i + 1): 1 for i in range(n - 1)}
    result = shortest_path_lengths(n, edges)
    assert result[(0, n - 1)] == n - 1
    assert result[(n - 1, 0)] == INF


def test_long_chain_fifty_nodes():
    n = 50
    edges = {(i, i + 1): 1 for i in range(n - 1)}
    result = shortest_path_lengths(n, edges)
    assert result[(0, 49)] == 49
    assert result[(10, 30)] == 20
    assert result[(30, 10)] == INF


@pytest.mark.parametrize("n", [2, 3, 4, 5, 9])
def test_directed_ring_unit_weights(n):
    edges = {(i, (i + 1) % n): 1 for i in range(n)}
    result = shortest_path_lengths(n, edges)
    for i in range(n):
        for j in range(n):
            expected = 0 if i == j else (j - i) % n
            assert result[(i, j)] == expected, (i, j)


def test_star_graph_through_hub():
    # hub 0 -> leaf i costs i; every leaf -> hub costs 1
    n = 5
    edges = {(0, i): i for i in range(1, n)}
    edges.update({(i, 0): 1 for i in range(1, n)})
    result = shortest_path_lengths(n, edges)
    for i in range(1, n):
        assert result[(0, i)] == i
        assert result[(i, 0)] == 1
        for j in range(1, n):
            if i != j:
                assert result[(i, j)] == 1 + j, (i, j)


def test_complete_graph_unit_weights():
    n = 6
    edges = {(i, j): 1 for i in range(n) for j in range(n) if i != j}
    result = shortest_path_lengths(n, edges)
    for i in range(n):
        for j in range(n):
            assert result[(i, j)] == (0 if i == j else 1)


def test_bipartite_directed_graph_two_hop_distances():
    # sources {0,1} -> middles {2,3} -> sinks {4,5}
    edges = {
        (0, 2): 1, (0, 3): 4,
        (1, 3): 1,
        (2, 4): 2, (2, 5): 7,
        (3, 4): 5, (3, 5): 1,
    }
    result = shortest_path_lengths(6, edges)
    # 0->4: 0-2-4 = 3 (vs 0-3-4 = 9)
    assert result[(0, 4)] == 3
    # 0->5: 0-3-5 = 5 (vs 0-2-5 = 8)
    assert result[(0, 5)] == 5
    # 1->4: 1-3-4 = 6
    assert result[(1, 4)] == 6
    # 1->5: 1-3-5 = 2
    assert result[(1, 5)] == 2
    assert result[(4, 0)] == INF


# ------------------------------------------------------- special weights


def test_zero_weight_edges():
    edges = {(0, 1): 0, (1, 2): 0, (2, 3): 0}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 3)] == 0


def test_zero_weight_self_consistent_with_diagonal():
    edges = {(0, 1): 0, (1, 0): 0}
    result = shortest_path_lengths(2, edges)
    assert result[(0, 1)] == 0
    assert result[(1, 0)] == 0
    assert result[(0, 0)] == 0


def test_negative_edge_shortens_path():
    # 0->1 (4), 1->2 (-3), 0->2 (2): via 1 costs 1, direct costs 2
    edges = {(0, 1): 4, (1, 2): -3, (0, 2): 2}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == 1
    assert result[(0, 1)] == 4


def test_negative_edges_on_dag():
    edges = {(0, 1): 5, (1, 2): -7, (2, 3): 2, (0, 3): 10}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 3)] == 0
    assert result[(0, 2)] == -2
    assert result[(1, 3)] == -5


def test_negative_cycle_free_cycle_keeps_diagonal_zero():
    # Cycle 0->1->0 has total weight 1 (nonnegative)
    edges = {(0, 1): 2, (1, 0): -1}
    result = shortest_path_lengths(2, edges)
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0
    assert result[(0, 1)] == 2
    assert result[(1, 0)] == -1


def test_zero_weight_cycle_keeps_diagonal_zero():
    # Cycle 0->1->2->0 has total weight 3 + (-3) + 0 = 0
    edges = {(0, 1): 3, (1, 2): -3, (2, 0): 0}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0
    assert result[(2, 2)] == 0
    # 0->2 via 1: 3 + (-3) = 0
    assert result[(0, 2)] == 0
    # 1->0 via 2: -3 + 0 = -3
    assert result[(1, 0)] == -3


def test_positive_cycle_does_not_change_diagonal():
    edges = {(0, 1): 1, (1, 2): 2, (2, 0): 3}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 0)] == 0
    assert result[(1, 1)] == 0
    assert result[(2, 2)] == 0
    assert result[(1, 0)] == 5
    assert result[(0, 2)] == 3


def test_negative_weights_with_no_cycles_in_chain():
    edges = {(0, 1): -1, (1, 2): -2, (2, 3): -3}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 1)] == -1
    assert result[(0, 2)] == -3
    assert result[(0, 3)] == -6
    assert result[(3, 0)] == INF


def test_float_weights_exact_sums():
    edges = {(0, 1): 0.5, (1, 2): 0.25, (0, 2): 1.0}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == 0.75


def test_large_integer_weights():
    big = 10**12
    edges = {(0, 1): big, (1, 2): big}
    result = shortest_path_lengths(3, edges)
    assert result[(0, 2)] == 2 * big


# ----------------------------------------------------- disconnected graphs


def test_two_disconnected_components():
    edges = {(0, 1): 3, (2, 3): 4}
    result = shortest_path_lengths(4, edges)
    assert result[(0, 1)] == 3
    assert result[(2, 3)] == 4
    assert result[(0, 2)] == INF
    assert result[(3, 1)] == INF


@pytest.mark.parametrize("src,dst", [(0, 2), (2, 0), (1, 3), (3, 1)])
def test_unreachable_pairs_are_inf(src, dst):
    edges = {(0, 1): 1, (2, 3): 1}
    result = shortest_path_lengths(4, edges)
    assert result[(src, dst)] == INF


def test_isolated_node_has_inf_to_and_from_others():
    edges = {(0, 1): 1}
    result = shortest_path_lengths(3, edges)
    assert result[(2, 0)] == INF
    assert result[(0, 2)] == INF
    assert result[(2, 2)] == 0


# ------------------------------------------------------------ input safety


def test_input_dict_not_mutated():
    edges = {(0, 1): 1, (1, 2): 2, (0, 2): 5}
    snapshot = dict(edges)
    shortest_path_lengths(3, edges)
    assert edges == snapshot


def test_input_dict_identity_preserved():
    edges = {(0, 1): 1}
    original_id = id(edges)
    shortest_path_lengths(2, edges)
    assert id(edges) == original_id


def test_repeated_calls_are_independent():
    edges = {(0, 1): 1, (1, 2): 1}
    first = shortest_path_lengths(3, edges)
    second = shortest_path_lengths(3, edges)
    assert first[(0, 2)] == second[(0, 2)] == 2
    first[(0, 2)] = 99
    assert shortest_path_lengths(3, edges)[(0, 2)] == 2


def test_result_is_not_shared_between_calls():
    first = shortest_path_lengths(2, {(0, 1): 1})
    second = shortest_path_lengths(2, {})
    assert first is not second
    assert second[(0, 1)] == INF
    assert first[(0, 1)] == 1


# ------------------------------------------------- property-based checks


@pytest.mark.parametrize("seed", range(20))
def test_triangle_inequality_holds_for_finite_distances(seed):
    rng = random.Random(3000 + seed)
    n = rng.randint(2, 8)
    edges = random_graph(rng, n, density=0.5, low=0, high=15)
    result = shortest_path_lengths(n, edges)
    for i in range(n):
        for j in range(n):
            for k in range(n):
                if result[(i, k)] != INF and result[(k, j)] != INF:
                    assert result[(i, j)] <= result[(i, k)] + result[(k, j)], (i, k, j)


@pytest.mark.parametrize("seed", range(20))
def test_finite_distance_iff_reachable(seed):
    rng = random.Random(4000 + seed)
    n = rng.randint(1, 9)
    edges = random_graph(rng, n, density=0.25, low=0, high=9)
    result = shortest_path_lengths(n, edges)
    reachable = reachable_pairs(n, edges)
    for i in range(n):
        for j in range(n):
            assert (result[(i, j)] != INF) == ((i, j) in reachable), (i, j)


# ------------------------------------------------- reference comparisons


@pytest.mark.parametrize("seed", range(30))
def test_random_nonnegative_graphs_match_reference(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 10)
    edges = random_graph(rng, n, density=0.4, low=0, high=20)
    assert_matches_reference(n, edges)


@pytest.mark.parametrize("seed", range(30))
def test_random_dag_with_negative_weights_matches_reference(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(1, 10)
    edges = random_graph(rng, n, density=0.5, low=-10, high=10, dag=True)
    assert_matches_reference(n, edges)


@pytest.mark.parametrize("seed", range(15))
def test_random_dense_graphs_match_reference(seed):
    rng = random.Random(2000 + seed)
    n = rng.randint(5, 12)
    edges = random_graph(rng, n, density=0.9, low=1, high=50)
    assert_matches_reference(n, edges)


@pytest.mark.parametrize("seed", range(10))
def test_random_sparse_graphs_with_zero_weights_match_reference(seed):
    rng = random.Random(5000 + seed)
    n = rng.randint(2, 10)
    edges = random_graph(rng, n, density=0.2, low=0, high=3)
    assert_matches_reference(n, edges)


# ------------------------------------------------------------ error cases


@pytest.mark.parametrize("bad_n", [None, 2.5, "3"])
def test_non_integer_n_raises_type_error(bad_n):
    with pytest.raises(TypeError):
        shortest_path_lengths(bad_n, {})


def test_none_edge_mapping_raises_type_error():
    with pytest.raises(TypeError):
        shortest_path_lengths(2, None)


def test_negative_n_yields_empty_result():
    assert len(shortest_path_lengths(-1, {})) == 0
