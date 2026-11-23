import itertools
import random

import pytest

from minimum_spanning_tree import minimum_spanning_tree


def total(edges, w):
    return sum(w[e] for e in edges)


def test_spec_example_with_ties():
    w = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(w) == {(1, 2), (3, 4), (1, 4)}


def test_empty_graph():
    assert minimum_spanning_tree({}) == set()


def test_single_edge():
    assert minimum_spanning_tree({(1, 2): 5}) == {(1, 2)}


def test_returns_set():
    assert isinstance(minimum_spanning_tree({(1, 2): 5}), set)


def test_triangle():
    w = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    assert minimum_spanning_tree(w) == {(1, 2), (2, 3)}


def test_triangle_reversed_insertion_order():
    w = {(1, 3): 3, (2, 3): 2, (1, 2): 1}
    assert minimum_spanning_tree(w) == {(1, 2), (2, 3)}


def test_triangle_heaviest_first_in_dict():
    w = {(1, 3): 9, (1, 2): 4, (2, 3): 5}
    assert minimum_spanning_tree(w) == {(1, 2), (2, 3)}


def test_path_graph_all_edges_kept():
    w = {(1, 2): 7, (2, 3): 1, (3, 4): 9, (4, 5): 3}
    assert minimum_spanning_tree(w) == set(w)


def test_square_with_diagonals():
    w = {(1, 2): 1, (2, 3): 2, (3, 4): 3, (4, 1): 4, (1, 3): 5, (2, 4): 6}
    assert minimum_spanning_tree(w) == {(1, 2), (2, 3), (3, 4)}


def test_merge_two_components():
    w = {(1, 2): 1, (3, 4): 2, (2, 3): 3, (1, 4): 4, (1, 3): 5}
    assert minimum_spanning_tree(w) == {(1, 2), (3, 4), (2, 3)}


def test_merge_larger_components_rejects_cycles():
    w = {
        (1, 2): 1,
        (2, 3): 2,
        (4, 5): 3,
        (5, 6): 4,
        (3, 4): 5,
        (1, 6): 6,
        (2, 5): 7,
        (1, 4): 8,
        (3, 6): 9,
    }
    assert minimum_spanning_tree(w) == {(1, 2), (2, 3), (4, 5), (5, 6), (3, 4)}


def test_merge_where_second_endpoint_group_is_large():
    # u is a singleton joining a big group via v
    w = {(2, 3): 1, (3, 4): 2, (4, 5): 3, (1, 2): 4, (1, 5): 5, (1, 3): 6, (1, 4): 7}
    assert minimum_spanning_tree(w) == {(2, 3), (3, 4), (4, 5), (1, 2)}


def test_star_graph():
    w = {(0, i): i for i in range(1, 6)}
    assert minimum_spanning_tree(w) == set(w)


def test_orientation_of_edges_preserved():
    w = {(2, 1): 1, (3, 2): 2, (3, 1): 3}
    assert minimum_spanning_tree(w) == {(2, 1), (3, 2)}


def test_string_nodes():
    w = {("a", "b"): 2, ("b", "c"): 1, ("a", "c"): 3}
    assert minimum_spanning_tree(w) == {("a", "b"), ("b", "c")}


def test_negative_weights():
    w = {(1, 2): -5, (2, 3): -1, (1, 3): -10}
    assert minimum_spanning_tree(w) == {(1, 3), (1, 2)}


def test_zero_weights():
    w = {(1, 2): 0, (2, 3): 5, (1, 3): 0}
    assert minimum_spanning_tree(w) == {(1, 2), (1, 3)}


def test_float_weights():
    w = {(1, 2): 0.5, (2, 3): 0.25, (1, 3): 0.75}
    assert minimum_spanning_tree(w) == {(1, 2), (2, 3)}


def test_equal_weights_triangle_stable_order():
    w = {(1, 2): 1, (2, 3): 1, (1, 3): 1}
    assert minimum_spanning_tree(w) == {(1, 2), (2, 3)}


def test_self_loop_ignored():
    w = {(1, 1): 0, (1, 2): 5, (2, 3): 6}
    assert minimum_spanning_tree(w) == {(1, 2), (2, 3)}


def test_input_not_mutated():
    w = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    copy = dict(w)
    minimum_spanning_tree(w)
    assert w == copy


def test_edge_count_is_n_minus_1_complete_graph():
    nodes = range(6)
    w = {}
    k = 1
    for e in itertools.combinations(nodes, 2):
        w[e] = k
        k += 1
    result = minimum_spanning_tree(w)
    assert len(result) == 5
    assert result == {(0, i) for i in range(1, 6)}


def _brute_min(w, n):
    best = None
    edges = list(w)
    for combo in itertools.combinations(edges, n - 1):
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x

        ok = True
        for u, v in combo:
            a, b = find(u), find(v)
            if a == b:
                ok = False
                break
            parent[a] = b
        if ok:
            t = sum(w[e] for e in combo)
            if best is None or t < best:
                best = t
    return best


@pytest.mark.parametrize("seed", range(8))
def test_total_weight_matches_bruteforce(seed):
    rng = random.Random(seed)
    n = 6
    w = {}
    # ensure connectivity with a random chain
    perm = list(range(n))
    rng.shuffle(perm)
    for a, b in zip(perm, perm[1:]):
        w[(min(a, b), max(a, b))] = rng.randint(1, 20)
    for e in itertools.combinations(range(n), 2):
        if e not in w and rng.random() < 0.5:
            w[e] = rng.randint(1, 20)
    result = minimum_spanning_tree(w)
    assert len(result) == n - 1
    assert result <= set(w)
    assert total(result, w) == _brute_min(w, n)
