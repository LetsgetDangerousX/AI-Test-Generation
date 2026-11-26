import heapq
import itertools
import random

import pytest

from minimum_spanning_tree import minimum_spanning_tree


SPEC_EXAMPLE = {
    (1, 2): 10,
    (2, 3): 15,
    (3, 4): 10,
    (1, 4): 10,
}


# ---------------------------------------------------------------------------
# Independent helpers (oracles) used to verify the implementation under test.
# ---------------------------------------------------------------------------

def vertices_of(weight_by_edge):
    result = set()
    for u, v in weight_by_edge:
        result.add(u)
        result.add(v)
    return result


def total_weight(weight_by_edge, edges):
    return sum(weight_by_edge[edge] for edge in edges)


class UnionFind:
    def __init__(self, items):
        self.parent = {item: item for item in items}

    def find(self, item):
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def union(self, a, b):
        root_a = self.find(a)
        root_b = self.find(b)
        if root_a == root_b:
            return False
        self.parent[root_a] = root_b
        return True


def is_spanning_tree(weight_by_edge, edges):
    verts = vertices_of(weight_by_edge)
    if not verts:
        return len(edges) == 0
    if len(edges) != len(verts) - 1:
        return False
    uf = UnionFind(verts)
    for u, v in edges:
        if not uf.union(u, v):
            return False  # cycle detected
    roots = {uf.find(vertex) for vertex in verts}
    return len(roots) == 1


def all_minimum_trees(weight_by_edge):
    """Brute force: return (minimum weight, list of frozensets achieving it)."""
    verts = vertices_of(weight_by_edge)
    k = len(verts) - 1
    best = None
    trees = []
    for combo in itertools.combinations(weight_by_edge, k):
        if not is_spanning_tree(weight_by_edge, combo):
            continue
        weight = total_weight(weight_by_edge, combo)
        if best is None or weight < best:
            best = weight
            trees = [frozenset(combo)]
        elif weight == best:
            trees.append(frozenset(combo))
    return best, trees


def prim_weight(weight_by_edge):
    """Independent Prim's algorithm: return the minimum spanning tree weight."""
    adjacency = {}
    for (u, v), weight in weight_by_edge.items():
        if u == v:
            continue
        adjacency.setdefault(u, []).append((weight, v))
        adjacency.setdefault(v, []).append((weight, u))
    verts = vertices_of(weight_by_edge)
    start = min(verts)
    seen = {start}
    heap = list(adjacency.get(start, []))
    heapq.heapify(heap)
    total = 0
    while heap and len(seen) < len(verts):
        weight, vertex = heapq.heappop(heap)
        if vertex in seen:
            continue
        seen.add(vertex)
        total += weight
        for item in adjacency.get(vertex, []):
            if item[1] not in seen:
                heapq.heappush(heap, item)
    assert len(seen) == len(verts), "helper received a disconnected graph"
    return total


def random_connected_edges(seed, n_vertices, extra_edges):
    rng = random.Random(seed)
    order = list(range(n_vertices))
    rng.shuffle(order)
    edges = []
    present = set()
    for i in range(1, n_vertices):
        new_vertex = order[i]
        anchor = order[rng.randrange(i)]
        edges.append((new_vertex, anchor))
        present.add(frozenset((new_vertex, anchor)))
    candidates = [
        (u, v)
        for u in range(n_vertices)
        for v in range(u + 1, n_vertices)
        if frozenset((u, v)) not in present
    ]
    rng.shuffle(candidates)
    for u, v in candidates[:extra_edges]:
        edges.append((u, v) if rng.random() < 0.5 else (v, u))
    return edges


def build_graph(seed, n_vertices, extra_edges, max_weight, distinct=False):
    edges = random_connected_edges(seed, n_vertices, extra_edges)
    rng = random.Random(seed * 7919 + 1)
    if distinct:
        weights = rng.sample(range(1, max_weight + 1), len(edges))
    else:
        weights = [rng.randint(1, max_weight) for _ in edges]
    return dict(zip(edges, weights))


# ---------------------------------------------------------------------------
# Specification example and basic output contract.
# ---------------------------------------------------------------------------

def test_spec_example_exact_result():
    assert minimum_spanning_tree(SPEC_EXAMPLE) == {(1, 2), (3, 4), (1, 4)}


def test_returns_set_instance():
    result = minimum_spanning_tree({(1, 2): 1, (2, 3): 2})
    assert isinstance(result, set)


def test_empty_graph_returns_empty_set():
    assert minimum_spanning_tree({}) == set()


def test_single_edge_is_returned():
    assert minimum_spanning_tree({(1, 2): 7}) == {(1, 2)}


def test_single_self_loop_yields_empty_tree():
    assert minimum_spanning_tree({(1, 1): 3}) == set()


def test_self_loop_not_selected_even_if_lightest():
    assert minimum_spanning_tree({(1, 1): 0, (1, 2): 5}) == {(1, 2)}


def test_self_loops_on_every_vertex_are_ignored():
    graph = {(1, 1): 1, (2, 2): 1, (3, 3): 1, (1, 2): 4, (2, 3): 5}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_adding_self_loop_does_not_change_tree():
    graph = dict(SPEC_EXAMPLE)
    graph[(2, 2)] = 0
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


# ---------------------------------------------------------------------------
# Small hand-checked topologies.
# ---------------------------------------------------------------------------

def test_triangle_drops_heaviest_edge():
    graph = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_triangle_drops_heaviest_when_listed_first():
    graph = {(1, 3): 9, (2, 3): 2, (1, 2): 1}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_path_graph_keeps_all_edges():
    graph = {(1, 2): 3, (2, 3): 1, (3, 4): 2}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3), (3, 4)}


def test_path_graph_with_equal_weights_keeps_all_edges():
    graph = {(0, 1): 9, (1, 2): 9, (2, 3): 9, (3, 4): 9}
    assert minimum_spanning_tree(graph) == set(graph)


def test_star_graph_keeps_all_edges():
    graph = {(0, 1): 5, (0, 2): 1, (0, 3): 4, (0, 4): 2}
    assert minimum_spanning_tree(graph) == set(graph)


def test_square_drops_exactly_heaviest_edge():
    graph = {(1, 2): 1, (2, 3): 2, (3, 4): 3, (4, 1): 4}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3), (3, 4)}


def test_square_with_diagonals_total_weight():
    graph = {
        (1, 2): 4,
        (2, 3): 4,
        (3, 4): 4,
        (4, 1): 4,
        (1, 3): 1,
        (2, 4): 2,
    }
    result = minimum_spanning_tree(graph)
    assert len(result) == 3
    assert is_spanning_tree(graph, result)
    assert total_weight(graph, result) == 7
    assert {(1, 3), (2, 4)} <= result


def test_zero_weight_edges_selected_exactly():
    graph = {(1, 2): 0, (2, 3): 0, (3, 4): 5, (1, 4): 0}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3), (1, 4)}


def test_negative_weights_are_handled():
    graph = {(1, 2): -5, (2, 3): -1, (1, 3): -3}
    assert minimum_spanning_tree(graph) == {(1, 2), (1, 3)}


def test_float_weights_exact_result():
    graph = {(1, 2): 0.5, (2, 3): 0.25, (1, 3): 0.125}
    assert minimum_spanning_tree(graph) == {(1, 3), (2, 3)}


def test_large_integer_weights():
    big = 10 ** 18
    graph = {(1, 2): big + 1, (2, 3): big, (1, 3): big + 2}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_heavy_edge_listed_first_is_not_selected():
    graph = {(1, 2): 100, (2, 3): 1, (3, 1): 2}
    assert minimum_spanning_tree(graph) == {(2, 3), (3, 1)}


def test_string_vertices():
    graph = {("a", "b"): 2, ("b", "c"): 1, ("a", "c"): 3}
    assert minimum_spanning_tree(graph) == {("a", "b"), ("b", "c")}


def test_tuple_vertices():
    p, q, r = (0, 0), (0, 1), (1, 0)
    graph = {(p, q): 4, (p, r): 1, (q, r): 2}
    assert minimum_spanning_tree(graph) == {(p, r), (q, r)}


# ---------------------------------------------------------------------------
# Output-shape and input-handling properties.
# ---------------------------------------------------------------------------

def test_returned_edges_keep_original_orientation():
    graph = {(2, 1): 1, (3, 2): 2, (1, 3): 5}
    assert minimum_spanning_tree(graph) == {(2, 1), (3, 2)}


def test_returned_edges_are_input_keys():
    result = minimum_spanning_tree(SPEC_EXAMPLE)
    assert result <= set(SPEC_EXAMPLE)


def test_input_dict_is_not_mutated():
    graph = {(1, 2): 3, (2, 3): 1, (1, 3): 2}
    snapshot = list(graph.items())
    minimum_spanning_tree(graph)
    assert list(graph.items()) == snapshot


def test_result_independent_of_insertion_order():
    base = {(1, 2): 4, (2, 3): 1, (3, 4): 3, (1, 4): 2, (1, 3): 5}
    expected = {(2, 3), (1, 4), (3, 4)}
    for permutation in itertools.permutations(base.items()):
        assert minimum_spanning_tree(dict(permutation)) == expected


def test_raising_weight_of_excluded_edge_keeps_tree():
    graph = dict(SPEC_EXAMPLE)
    graph[(2, 3)] = 100
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


def test_lowering_weight_of_excluded_edge_swaps_it_in():
    graph = {(1, 2): 5, (2, 3): 6, (1, 3): 7}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}
    graph[(1, 3)] = 0
    assert minimum_spanning_tree(graph) == {(1, 3), (1, 2)}


@pytest.mark.parametrize("n", [2, 3, 4, 5, 8])
def test_complete_graph_equal_weights_gives_spanning_tree(n):
    graph = {(u, v): 1 for u in range(n) for v in range(u + 1, n)}
    result = minimum_spanning_tree(graph)
    assert len(result) == n - 1
    assert is_spanning_tree(graph, result)


# ---------------------------------------------------------------------------
# Error conditions.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_key", [(1, 2, 3), (1,)])
def test_malformed_edge_key_raises_value_error(bad_key):
    with pytest.raises(ValueError):
        minimum_spanning_tree({bad_key: 1})


def test_none_weight_mixed_with_numbers_raises_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({(1, 2): None, (2, 3): 1})


# ---------------------------------------------------------------------------
# Property-style and oracle-based tests on deterministic random graphs.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(30))
def test_result_is_spanning_tree_random_graphs(seed):
    n = 2 + seed % 5
    extra = seed % 4
    graph = build_graph(seed, n, extra, max_weight=5)
    result = minimum_spanning_tree(graph)
    assert result <= set(graph)
    assert is_spanning_tree(graph, result)


@pytest.mark.parametrize("seed", range(30))
def test_total_weight_is_minimal_bruteforce(seed):
    n = 2 + seed % 5
    extra = seed % 4
    graph = build_graph(seed, n, extra, max_weight=5)
    result = minimum_spanning_tree(graph)
    best, _ = all_minimum_trees(graph)
    assert total_weight(graph, result) == best


@pytest.mark.parametrize("seed", range(30))
def test_distinct_weights_yield_unique_minimum_tree(seed):
    n = 2 + seed % 5
    extra = seed % 4
    graph = build_graph(seed, n, extra, max_weight=1000, distinct=True)
    _, trees = all_minimum_trees(graph)
    assert len(trees) == 1
    assert minimum_spanning_tree(graph) == set(trees[0])


@pytest.mark.parametrize("seed", range(10))
def test_matches_prim_on_medium_graphs(seed):
    n = 10 + 3 * seed
    graph = build_graph(seed, n, extra_edges=n, max_weight=50)
    result = minimum_spanning_tree(graph)
    assert len(result) == n - 1
    assert is_spanning_tree(graph, result)
    assert total_weight(graph, result) == prim_weight(graph)


def test_grid_graph_matches_prim_and_is_spanning_tree():
    width, height = 5, 5
    graph = {}
    for r in range(height):
        for c in range(width):
            node = r * width + c
            if c + 1 < width:
                graph[(node, node + 1)] = (r * 7 + c * 11) % 13 + 1
            if r + 1 < height:
                graph[(node, node + width)] = (r * 5 + c * 3) % 11 + 1
    result = minimum_spanning_tree(graph)
    assert len(result) == width * height - 1
    assert is_spanning_tree(graph, result)
    assert total_weight(graph, result) == prim_weight(graph)
