import heapq
import random

import pytest

from shortest_path_lengths import shortest_path_lengths

INF = float("inf")


def expected_matrix(n, finite):
    """Build the full expected result: 0 on the diagonal, inf elsewhere,
    then overridden by the finite shortest-path lengths given in `finite`."""
    expected = {(i, j): (0 if i == j else INF) for i in range(n) for j in range(n)}
    expected.update(finite)
    return expected


def reference_all_pairs(n, edges):
    """Independent reference: Dijkstra from each source. Only valid for
    non-negative edge weights and edges without self-loops."""
    adjacency = [[] for _ in range(n)]
    for (u, v), w in edges.items():
        adjacency[u].append((v, w))

    result = {}
    for source in range(n):
        dist = [INF] * n
        dist[source] = 0
        heap = [(0, source)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, w in adjacency[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        for target in range(n):
            result[(source, target)] = dist[target]
    return result


# ---------- empty and trivial graphs ----------

def test_zero_nodes_returns_empty_result():
    assert dict(shortest_path_lengths(0, {})) == {}


def test_single_node_no_edges_has_zero_diagonal():
    assert dict(shortest_path_lengths(1, {})) == {(0, 0): 0}


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_no_edges_only_diagonal_is_zero(n):
    result = dict(shortest_path_lengths(n, {}))
    assert result == expected_matrix(n, {})


# ---------- basic directed paths ----------

def test_single_edge_is_directed():
    result = dict(shortest_path_lengths(2, {(0, 1): 5}))
    assert result == {(0, 0): 0, (0, 1): 5, (1, 0): INF, (1, 1): 0}


def test_two_hop_path_sums_weights():
    result = dict(shortest_path_lengths(3, {(0, 1): 1, (1, 2): 2}))
    assert result[(0, 2)] == 3
    assert result[(2, 0)] == INF
    assert result == expected_matrix(3, {(0, 1): 1, (1, 2): 2, (0, 2): 3})


@pytest.mark.parametrize(
    "direct, detour_a, detour_b, expected",
    [
        (10, 1, 2, 3),   # detour shorter than direct edge
        (2, 1, 2, 2),    # direct edge equals detour length
        (1, 5, 5, 1),    # direct edge shorter than detour
    ],
)
def test_direct_edge_versus_detour(direct, detour_a, detour_b, expected):
    edges = {(0, 2): direct, (0, 1): detour_a, (1, 2): detour_b}
    result = dict(shortest_path_lengths(3, edges))
    assert result[(0, 2)] == expected


def test_multiple_paths_of_equal_length():
    edges = {(0, 1): 1, (1, 3): 1, (0, 2): 1, (2, 3): 1}
    result = dict(shortest_path_lengths(4, edges))
    assert result[(0, 3)] == 2


@pytest.mark.parametrize(
    "edges, source, target, expected",
    [
        # high-index intermediate node is cheapest
        ({(0, 3): 10, (3, 1): 1, (0, 1): 20}, 0, 1, 11),
        # middle-index intermediate node
        ({(0, 1): 9, (1, 2): 9, (0, 2): 100}, 0, 2, 18),
        # two intermediates, path goes through node 2 then node 1
        ({(0, 2): 1, (2, 1): 1, (0, 1): 5}, 0, 1, 2),
    ],
)
def test_intermediate_node_order_does_not_matter(edges, source, target, expected):
    n = 1 + max(max(u, v) for (u, v) in edges)
    result = dict(shortest_path_lengths(n, edges))
    assert result[(source, target)] == expected


# ---------- negative weights (no negative cycles) ----------

def test_negative_edge_in_dag():
    result = dict(shortest_path_lengths(3, {(0, 1): 2, (1, 2): -5}))
    assert result[(0, 2)] == -3
    assert result[(1, 2)] == -5
    assert result[(2, 0)] == INF


def test_negative_edge_beats_direct_edge():
    edges = {(0, 1): 4, (1, 2): -3, (0, 2): 2}
    result = dict(shortest_path_lengths(3, edges))
    assert result[(0, 2)] == 1
    assert result[(0, 1)] == 4
    assert result[(1, 2)] == -3


def test_negative_edges_with_cycle_but_no_negative_cycle():
    # 0->1->2->0 has total weight 1 + (-2) + 2 = 1 > 0, so no negative cycle.
    edges = {(0, 1): 1, (1, 2): -2, (2, 0): 2}
    result = dict(shortest_path_lengths(3, edges))
    assert result[(0, 2)] == -1
    assert result[(1, 0)] == 0
    assert result[(2, 1)] == 3


# ---------- numeric types and special values ----------

def test_float_weights_are_summed_exactly():
    result = dict(shortest_path_lengths(3, {(0, 1): 0.5, (1, 2): 0.25}))
    assert result[(0, 2)] == 0.75


def test_zero_weight_edges_in_both_directions():
    result = dict(shortest_path_lengths(2, {(0, 1): 0, (1, 0): 0}))
    assert result == {(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 0}


def test_unreachable_pairs_are_infinite():
    result = dict(shortest_path_lengths(3, {(0, 1): 7}))
    assert result[(1, 0)] == INF
    assert result[(2, 0)] == INF
    assert result[(0, 2)] == INF


def test_unreachable_stays_infinite_with_negative_edges_elsewhere():
    result = dict(shortest_path_lengths(4, {(0, 1): -2, (2, 3): -4}))
    assert result[(0, 1)] == -2
    assert result[(2, 3)] == -4
    assert result[(0, 3)] == INF
    assert result[(3, 2)] == INF


# ---------- structural cases ----------

def test_directed_cycle_distances():
    edges = {(0, 1): 1, (1, 2): 1, (2, 0): 1}
    result = dict(shortest_path_lengths(3, edges))
    assert result == expected_matrix(
        3,
        {
            (0, 1): 1, (0, 2): 2,
            (1, 0): 2, (1, 2): 1,
            (2, 0): 1, (2, 1): 2,
        },
    )


def test_disconnected_components_are_independent():
    edges = {(0, 1): 3, (2, 3): 4}
    result = dict(shortest_path_lengths(4, edges))
    assert result == expected_matrix(4, {(0, 1): 3, (2, 3): 4})


def test_long_chain_accumulates_all_weights():
    n = 10
    edges = {(i, i + 1): i + 1 for i in range(n - 1)}
    result = dict(shortest_path_lengths(n, edges))
    for i in range(n):
        running = 0
        for j in range(i + 1, n):
            running += j  # weight of edge (j-1, j) is j
            assert result[(i, j)] == running
        assert result[(i, i)] == 0


def test_output_contains_exactly_n_squared_pairs():
    n = 4
    edges = {(0, 1): 1, (2, 3): 2, (3, 0): 5}
    result = dict(shortest_path_lengths(n, edges))
    assert len(result) == n * n
    assert set(result) == {(i, j) for i in range(n) for j in range(n)}


def test_input_edge_dict_is_not_mutated():
    edges = {(0, 1): 2, (1, 2): 3}
    snapshot = dict(edges)
    shortest_path_lengths(3, edges)
    assert edges == snapshot


def test_repeated_calls_are_independent():
    edges = {(0, 1): 1, (1, 2): 1}
    first = dict(shortest_path_lengths(3, edges))
    second = dict(shortest_path_lengths(3, edges))
    assert first == second


# ---------- randomized cross-check against Dijkstra (fixed seeds) ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_matches_dijkstra_on_random_nonnegative_graphs(seed):
    rng = random.Random(seed)
    n = 7
    edges = {}
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < 0.4:
                edges[(i, j)] = rng.randint(1, 20)

    result = dict(shortest_path_lengths(n, edges))
    assert result == reference_all_pairs(n, edges)


# ---------- error conditions ----------

@pytest.mark.parametrize("bad_n", [2.5, "3", None])
def test_non_integer_node_count_raises_type_error(bad_n):
    with pytest.raises(TypeError):
        shortest_path_lengths(bad_n, {})
