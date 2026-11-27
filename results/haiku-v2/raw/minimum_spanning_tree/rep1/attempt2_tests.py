import heapq
import itertools
import random

import pytest

from minimum_spanning_tree import minimum_spanning_tree


def _is_spanning_tree(edges, vertices):
    """Return True if `edges` form a spanning tree over `vertices`."""
    if not vertices:
        return not edges
    parent = {v: v for v in vertices}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:  # cycle
            return False
        parent[ru] = rv
    return len({find(v) for v in vertices}) == 1


def _vertices_of(weight_by_edge):
    return {node for edge in weight_by_edge for node in edge}


def _total(weight_by_edge, edges):
    return sum(weight_by_edge[e] for e in edges)


def _random_connected_graph(seed):
    """Build a small connected weighted graph on vertices 0..n-1 from a fixed seed."""
    rng = random.Random(seed)
    n = rng.randint(2, 6)
    weights = {}
    for i in range(1, n):
        j = rng.randrange(i)
        weights[(j, i)] = rng.randint(1, 9)
    remaining = [
        (i, j) for i in range(n) for j in range(i + 1, n) if (i, j) not in weights
    ]
    extra = rng.sample(remaining, k=rng.randint(0, len(remaining)))
    for pair in extra:
        weights[pair] = rng.randint(1, 9)
    return weights


def _larger_connected_graph(seed):
    """Build a connected graph with 10-30 vertices from a fixed seed."""
    rng = random.Random(seed)
    n = rng.randint(10, 30)
    weights = {}
    for i in range(1, n):
        j = rng.randrange(i)
        weights[(j, i)] = rng.randint(1, 50)
    remaining = [
        (i, j) for i in range(n) for j in range(i + 1, n) if (i, j) not in weights
    ]
    extra = rng.sample(remaining, k=min(len(remaining), 2 * n))
    for pair in extra:
        weights[pair] = rng.randint(1, 50)
    return weights


def _brute_force_min_weight(weight_by_edge):
    vertices = _vertices_of(weight_by_edge)
    n = len(vertices)
    best = None
    for combo in itertools.combinations(weight_by_edge.items(), n - 1):
        edges = [e for e, _ in combo]
        if _is_spanning_tree(edges, vertices):
            total = sum(w for _, w in combo)
            if best is None or total < best:
                best = total
    return best


def _prim_total(weight_by_edge):
    """Reference MST weight via Prim's algorithm (connected graph, no self-loops)."""
    adj = {}
    for (u, v), w in weight_by_edge.items():
        if u == v:
            continue
        adj.setdefault(u, []).append((w, v))
        adj.setdefault(v, []).append((w, u))
    nodes = _vertices_of(weight_by_edge)
    start = min(nodes)
    seen = {start}
    heap = list(adj.get(start, []))
    heapq.heapify(heap)
    total = 0
    while heap and len(seen) < len(nodes):
        w, v = heapq.heappop(heap)
        if v in seen:
            continue
        seen.add(v)
        total += w
        for item in adj[v]:
            if item[1] not in seen:
                heapq.heappush(heap, item)
    return total


# ---------- Spec example and small exact cases ----------

def test_spec_example_exact():
    result = minimum_spanning_tree({
        (1, 2): 10,
        (2, 3): 15,
        (3, 4): 10,
        (1, 4): 10,
    })
    assert result == {(1, 2), (3, 4), (1, 4)}


def test_triangle_drops_heaviest_edge():
    weights = {("a", "b"): 1, ("b", "c"): 2, ("a", "c"): 3}
    assert minimum_spanning_tree(weights) == {("a", "b"), ("b", "c")}


def test_four_cycle_drops_heaviest_edge():
    weights = {
        ("a", "b"): 4,
        ("b", "c"): 1,
        ("c", "d"): 2,
        ("d", "a"): 3,
    }
    assert minimum_spanning_tree(weights) == {("b", "c"), ("c", "d"), ("d", "a")}


def test_path_graph_keeps_all_edges():
    weights = {(1, 2): 5, (2, 3): 1, (3, 4): 7, (4, 5): 2}
    assert minimum_spanning_tree(weights) == set(weights)


def test_star_graph_keeps_all_edges():
    weights = {(0, 1): 3, (0, 2): 1, (0, 3): 2, (0, 4): 4}
    assert minimum_spanning_tree(weights) == set(weights)


def test_result_is_set_type():
    result = minimum_spanning_tree({(1, 2): 1})
    assert isinstance(result, set)


def test_single_edge_graph():
    assert minimum_spanning_tree({(1, 2): 7}) == {(1, 2)}


def test_empty_graph_returns_empty_set():
    assert minimum_spanning_tree({}) == set()


def test_only_self_loop_returns_empty_set():
    assert minimum_spanning_tree({(1, 1): 0}) == set()


def test_self_loop_is_ignored_even_when_cheapest():
    assert minimum_spanning_tree({(1, 1): 0, (1, 2): 5}) == {(1, 2)}


def test_self_loop_is_ignored_in_larger_graph():
    weights = {(1, 1): -100, (1, 2): 3, (2, 3): 4, (1, 3): 10}
    assert minimum_spanning_tree(weights) == {(1, 2), (2, 3)}


def test_parallel_edges_keep_cheaper_orientation():
    assert minimum_spanning_tree({(1, 2): 5, (2, 1): 3}) == {(2, 1)}


def test_parallel_edges_equal_weight_keeps_exactly_one():
    result = minimum_spanning_tree({(1, 2): 4, (2, 1): 4})
    assert len(result) == 1
    assert result <= {(1, 2), (2, 1)}


# ---------- Group merging (exercises the relabel loop) ----------

def test_merge_relabels_nodes_of_absorbed_group():
    # Edge (3, 4) merges the group {4, 5} into {1, 2, 3}. If node 5 were not
    # relabeled, edge (1, 5) would wrongly be added as a cycle-closing edge.
    weights = {(1, 2): 1, (2, 3): 1, (4, 5): 1, (3, 4): 2, (1, 5): 3}
    result = minimum_spanning_tree(weights)
    assert result == {(1, 2), (2, 3), (4, 5), (3, 4)}
    assert _total(weights, result) == 5


@pytest.mark.parametrize("bridge", [(3, 4), (4, 3)])
def test_merge_works_in_either_orientation(bridge):
    weights = {(1, 2): 1, (2, 3): 1, (4, 5): 1, (1, 5): 3}
    weights[bridge] = 2
    result = minimum_spanning_tree(weights)
    assert result == {(1, 2), (2, 3), (4, 5), bridge}


def test_chain_of_merges_builds_single_component():
    weights = {
        (1, 2): 1, (3, 4): 1, (5, 6): 1,
        (2, 3): 2, (4, 5): 2,
        (1, 6): 3, (2, 5): 3,
    }
    result = minimum_spanning_tree(weights)
    assert len(result) == 5
    assert _is_spanning_tree(result, {1, 2, 3, 4, 5, 6})
    assert _total(weights, result) == 1 + 1 + 1 + 2 + 2


def test_cycle_closing_edge_inside_merged_group_is_rejected():
    # After (2, 3) merges everything into one group, both (1, 4) and (1, 3)
    # close cycles and must be skipped.
    weights = {(1, 2): 1, (3, 4): 1, (2, 3): 2, (1, 4): 3, (1, 3): 4}
    result = minimum_spanning_tree(weights)
    assert result == {(1, 2), (3, 4), (2, 3)}
    assert _total(weights, result) == 4


def test_absorbing_multi_node_group_relabels_all_members():
    # Group {3, 4, 5} is absorbed into {1, 2} by edge (2, 3). Afterwards,
    # (1, 5) and (4, 1) must be recognised as cycle-closing and rejected.
    weights = {
        (3, 4): 1, (4, 5): 1,
        (1, 2): 2,
        (2, 3): 3,
        (1, 5): 4,
        (1, 4): 5,
    }
    result = minimum_spanning_tree(weights)
    assert result == {(3, 4), (4, 5), (1, 2), (2, 3)}
    assert _total(weights, result) == 7


# ---------- Weight types and boundary values ----------

def test_zero_weight_edges_are_included():
    weights = {(1, 2): 0, (2, 3): 0, (1, 3): 1}
    assert minimum_spanning_tree(weights) == {(1, 2), (2, 3)}


def test_negative_weights():
    weights = {(1, 2): -5, (2, 3): -1, (1, 3): -10}
    assert minimum_spanning_tree(weights) == {(1, 3), (1, 2)}


def test_negative_weights_total_is_minimal():
    weights = {(1, 2): -5, (2, 3): -1, (1, 3): -10}
    result = minimum_spanning_tree(weights)
    assert _total(weights, result) == -15


def test_float_weights():
    weights = {(1, 2): 0.5, (2, 3): 0.25, (1, 3): 0.75}
    assert minimum_spanning_tree(weights) == {(2, 3), (1, 2)}


def test_very_large_integer_weights():
    big = 10 ** 18
    weights = {(1, 2): big, (2, 3): big + 1, (1, 3): big + 2}
    assert minimum_spanning_tree(weights) == {(1, 2), (2, 3)}


def test_string_vertices():
    weights = {("a", "b"): 2, ("b", "c"): 1, ("a", "c"): 1}
    assert minimum_spanning_tree(weights) == {("b", "c"), ("a", "c")}


def test_tuple_vertices():
    weights = {((0, 0), (0, 1)): 1, ((0, 1), (1, 1)): 2, ((0, 0), (1, 1)): 5}
    assert minimum_spanning_tree(weights) == {((0, 0), (0, 1)), ((0, 1), (1, 1))}


def test_mixed_type_vertices():
    weights = {(1, "a"): 1, ("a", 2.5): 2, (2.5, 1): 3}
    assert minimum_spanning_tree(weights) == {(1, "a"), ("a", 2.5)}


# ---------- Ties and order independence ----------

def test_all_equal_weights_on_triangle_gives_two_edges():
    weights = {(1, 2): 1, (2, 3): 1, (1, 3): 1}
    result = minimum_spanning_tree(weights)
    assert len(result) == 2
    assert _is_spanning_tree(result, {1, 2, 3})


def test_all_equal_weights_on_k4_is_spanning_tree():
    weights = {
        (1, 2): 1, (1, 3): 1, (1, 4): 1,
        (2, 3): 1, (2, 4): 1, (3, 4): 1,
    }
    result = minimum_spanning_tree(weights)
    assert len(result) == 3
    assert _is_spanning_tree(result, {1, 2, 3, 4})
    assert _total(weights, result) == 3


def test_distinct_weights_result_independent_of_insertion_order():
    weights = {
        (1, 2): 4, (2, 3): 8, (3, 4): 2,
        (4, 1): 6, (1, 3): 9, (2, 4): 3,
    }
    forward = minimum_spanning_tree(weights)
    reversed_order = dict(reversed(list(weights.items())))
    assert minimum_spanning_tree(reversed_order) == forward
    assert forward == {(3, 4), (2, 4), (1, 2)}


def test_repeated_calls_are_deterministic():
    weights = {(1, 2): 3, (2, 3): 3, (1, 3): 3, (3, 4): 1}
    first = minimum_spanning_tree(weights)
    second = minimum_spanning_tree(weights)
    assert first == second


# ---------- Input handling ----------

def test_input_dict_is_not_mutated():
    weights = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    snapshot = dict(weights)
    keys_before = list(weights)
    minimum_spanning_tree(weights)
    assert weights == snapshot
    assert list(weights) == keys_before


def test_result_edges_come_from_input_keys():
    weights = {(1, 2): 3, (2, 3): 1, (3, 1): 2}
    result = minimum_spanning_tree(weights)
    assert result <= set(weights)


# ---------- Error conditions ----------

def test_none_input_raises_error():
    # The implementation calls __getitem__ on the input, so None fails with
    # AttributeError rather than a TypeError raised by a type check.
    with pytest.raises((TypeError, AttributeError)):
        minimum_spanning_tree(None)


def test_non_iterable_edge_key_raises_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({5: 1})


def test_three_element_edge_key_raises_value_error():
    with pytest.raises(ValueError):
        minimum_spanning_tree({(1, 2, 3): 1})


def test_unhashable_vertex_raises_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({(["a"], "b"): 1})


def test_incomparable_weights_raise_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({(1, 2): None, (2, 3): 1})


# ---------- Property tests against brute force (fixed seeds) ----------

@pytest.mark.parametrize("seed", range(40))
def test_matches_brute_force_minimum_weight(seed):
    weights = _random_connected_graph(seed)
    vertices = _vertices_of(weights)
    result = minimum_spanning_tree(weights)

    assert isinstance(result, set)
    assert result <= set(weights)
    assert _is_spanning_tree(result, vertices)
    assert _total(weights, result) == _brute_force_min_weight(weights)


@pytest.mark.parametrize("seed", range(10))
def test_result_size_is_vertex_count_minus_one(seed):
    weights = _random_connected_graph(seed)
    result = minimum_spanning_tree(weights)
    assert len(result) == len(_vertices_of(weights)) - 1


# ---------- Larger graphs checked against Prim's algorithm (fixed seeds) ----------

@pytest.mark.parametrize("seed", range(25))
def test_larger_graph_matches_prim_total(seed):
    weights = _larger_connected_graph(seed)
    vertices = _vertices_of(weights)
    result = minimum_spanning_tree(weights)

    assert result <= set(weights)
    assert len(result) == len(vertices) - 1
    assert _is_spanning_tree(result, vertices)
    assert _total(weights, result) == _prim_total(weights)
