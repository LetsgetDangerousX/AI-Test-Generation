import random

import pytest

from minimum_spanning_tree import minimum_spanning_tree


def total(weights, edges):
    return sum(weights[e] for e in edges)


def prim_weight(weights, nodes):
    nodes = list(nodes)
    seen = {nodes[0]}
    w_sum = 0
    while len(seen) < len(nodes):
        best = None
        for (u, v), w in weights.items():
            if (u in seen) != (v in seen):
                if best is None or w < best[0]:
                    best = (w, u, v)
        w_sum += best[0]
        seen.add(best[1])
        seen.add(best[2])
    return w_sum


def is_spanning_tree(edges, nodes):
    parent = {n: n for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:
            return False
        parent[ru] = rv
    return len({find(n) for n in nodes}) == 1


def test_empty():
    assert minimum_spanning_tree({}) == set()


def test_returns_set():
    assert isinstance(minimum_spanning_tree({(1, 2): 1}), set)


def test_single_edge():
    assert minimum_spanning_tree({(1, 2): 5}) == {(1, 2)}


def test_spec_example():
    g = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(g) == {(1, 2), (3, 4), (1, 4)}


def test_triangle_drops_heaviest():
    g = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3)}


def test_triangle_drops_heaviest_regardless_of_insertion_order():
    g = {(1, 3): 3, (2, 3): 2, (1, 2): 1}
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3)}


def test_triangle_heaviest_first_key():
    g = {(1, 2): 9, (2, 3): 1, (1, 3): 2}
    assert minimum_spanning_tree(g) == {(2, 3), (1, 3)}


def test_path_graph_keeps_all():
    g = {(1, 2): 4, (2, 3): 1, (3, 4): 7}
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3), (3, 4)}


def test_group_merging_rejects_cross_edges():
    g = {(1, 2): 1, (3, 4): 2, (2, 3): 3, (1, 4): 4, (1, 3): 5, (2, 4): 6}
    assert minimum_spanning_tree(g) == {(1, 2), (3, 4), (2, 3)}


def test_merge_of_larger_groups_updates_all_members():
    g = {
        (1, 2): 1, (2, 3): 2,
        (4, 5): 3, (5, 6): 4,
        (3, 4): 5,
        (1, 6): 6, (2, 5): 7, (1, 5): 8, (3, 6): 9,
    }
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3), (4, 5), (5, 6), (3, 4)}


def test_merge_where_second_node_group_is_larger():
    g = {
        (3, 4): 1, (4, 5): 2, (5, 6): 3,
        (1, 2): 4,
        (2, 6): 5,
        (1, 3): 6, (1, 5): 7, (2, 4): 8,
    }
    assert minimum_spanning_tree(g) == {(3, 4), (4, 5), (5, 6), (1, 2), (2, 6)}


def test_edge_orientation_preserved():
    g = {(2, 1): 1, (3, 2): 2, (1, 3): 3}
    assert minimum_spanning_tree(g) == {(2, 1), (3, 2)}


def test_negative_weights():
    g = {(1, 2): -5, (2, 3): -1, (1, 3): -10}
    assert minimum_spanning_tree(g) == {(1, 3), (1, 2)}


def test_zero_weights():
    g = {(1, 2): 0, (2, 3): 5, (1, 3): 3}
    assert minimum_spanning_tree(g) == {(1, 2), (1, 3)}


def test_float_weights():
    g = {(1, 2): 0.5, (2, 3): 0.25, (1, 3): 0.75}
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3)}


def test_string_nodes():
    g = {("a", "b"): 3, ("b", "c"): 1, ("a", "c"): 2}
    assert minimum_spanning_tree(g) == {("b", "c"), ("a", "c")}


def test_self_loop_ignored():
    g = {(1, 1): 0, (1, 2): 1}
    assert minimum_spanning_tree(g) == {(1, 2)}


def test_star_graph():
    g = {(0, i): i for i in range(1, 6)}
    assert minimum_spanning_tree(g) == set(g)


def test_input_not_mutated():
    g = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    copy = dict(g)
    minimum_spanning_tree(g)
    assert g == copy


def test_square_with_diagonal():
    g = {(1, 2): 1, (2, 3): 1, (3, 4): 1, (4, 1): 5, (1, 3): 4}
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3), (3, 4)}


def test_heavy_edge_required_as_bridge():
    g = {(1, 2): 1, (2, 3): 1, (1, 3): 1, (3, 4): 100, (4, 5): 50}
    res = minimum_spanning_tree(g)
    assert (3, 4) in res and (4, 5) in res
    assert len(res) == 4
    assert total(g, res) == 152


@pytest.mark.parametrize("seed", range(8))
def test_random_complete_graphs(seed):
    rng = random.Random(seed)
    n = 7
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    ws = rng.sample(range(1, 1000), len(pairs))
    g = dict(zip(pairs, ws))
    res = minimum_spanning_tree(g)
    assert len(res) == n - 1
    assert res <= set(g)
    assert is_spanning_tree(res, range(n))
    assert total(g, res) == prim_weight(g, range(n))
