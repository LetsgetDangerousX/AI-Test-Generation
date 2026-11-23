import pytest

from minimum_spanning_tree import minimum_spanning_tree


def test_docstring_example():
    g = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(g) == {(1, 2), (3, 4), (1, 4)}


def test_empty_graph():
    assert minimum_spanning_tree({}) == set()


def test_returns_set():
    assert isinstance(minimum_spanning_tree({(1, 2): 1}), set)


def test_single_edge():
    assert minimum_spanning_tree({(1, 2): 5}) == {(1, 2)}


def test_edge_orientation_preserved():
    assert minimum_spanning_tree({(2, 1): 5}) == {(2, 1)}


def test_triangle_drops_heaviest():
    g = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3)}


@pytest.mark.parametrize(
    "heavy",
    [(1, 2), (2, 3), (1, 3)],
)
def test_triangle_drops_whichever_is_heaviest(heavy):
    edges = [(1, 2), (2, 3), (1, 3)]
    g = {e: (10 if e == heavy else 1 + i) for i, e in enumerate(edges)}
    expected = set(edges) - {heavy}
    assert minimum_spanning_tree(g) == expected


def test_path_graph_keeps_all_edges():
    g = {(1, 2): 3, (2, 3): 1, (3, 4): 2, (4, 5): 9}
    assert minimum_spanning_tree(g) == set(g)


def test_insertion_order_does_not_matter_distinct_weights():
    items = [((1, 2), 1), ((3, 4), 2), ((5, 6), 3), ((2, 3), 4),
             ((4, 5), 5), ((1, 6), 6), ((1, 3), 7)]
    expected = {(1, 2), (3, 4), (5, 6), (2, 3), (4, 5)}
    assert minimum_spanning_tree(dict(items)) == expected
    assert minimum_spanning_tree(dict(reversed(items))) == expected


def test_merging_components_updates_all_members():
    # After merging {1,2} and {3,4}, edge (1,4) and (2,3) must be rejected
    g = {(1, 2): 1, (3, 4): 2, (2, 3): 3, (1, 4): 4, (2, 4): 5, (1, 3): 6}
    assert minimum_spanning_tree(g) == {(1, 2), (3, 4), (2, 3)}


def test_merge_where_second_endpoint_group_is_larger():
    g = {(2, 3): 1, (3, 4): 2, (1, 2): 3, (1, 4): 4, (1, 3): 5}
    assert minimum_spanning_tree(g) == {(2, 3), (3, 4), (1, 2)}


def test_three_components_joined():
    g = {(1, 2): 1, (3, 4): 2, (5, 6): 3, (2, 3): 4, (4, 5): 5,
         (1, 6): 6, (1, 4): 7}
    assert minimum_spanning_tree(g) == {(1, 2), (3, 4), (5, 6), (2, 3), (4, 5)}


def test_star_in_complete_graph():
    g = {(i, j): i * j for i in range(1, 6) for j in range(i + 1, 6)}
    assert minimum_spanning_tree(g) == {(1, 2), (1, 3), (1, 4), (1, 5)}


def test_negative_weights():
    g = {(1, 2): -5, (2, 3): -1, (1, 3): -10}
    assert minimum_spanning_tree(g) == {(1, 3), (1, 2)}


def test_zero_weights():
    g = {(1, 2): 0, (2, 3): 0, (1, 3): 5}
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3)}


def test_float_weights():
    g = {("a", "b"): 0.5, ("b", "c"): 0.25, ("a", "c"): 0.75}
    assert minimum_spanning_tree(g) == {("a", "b"), ("b", "c")}


def test_string_nodes():
    g = {("x", "y"): 2, ("y", "z"): 1, ("x", "z"): 3, ("z", "w"): 4}
    assert minimum_spanning_tree(g) == {("x", "y"), ("y", "z"), ("z", "w")}


def test_ties_resolved_by_insertion_order():
    g = {(1, 2): 1, (2, 3): 1, (1, 3): 1}
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3)}


def test_tie_four_cycle():
    g = {(1, 2): 7, (2, 3): 7, (3, 4): 7, (4, 1): 7}
    assert minimum_spanning_tree(g) == {(1, 2), (2, 3), (3, 4)}


def test_edge_count_is_nodes_minus_one():
    n = 8
    g = {(i, j): (i * 7 + j * 3) % 11 + i + j * 0.01
         for i in range(n) for j in range(i + 1, n)}
    assert len(minimum_spanning_tree(g)) == n - 1


def test_total_weight_minimal_known_graph():
    g = {(0, 1): 4, (0, 7): 8, (1, 2): 8, (1, 7): 11, (2, 3): 7,
         (2, 8): 2, (2, 5): 4, (3, 4): 9, (3, 5): 14, (4, 5): 10,
         (5, 6): 2, (6, 7): 1, (6, 8): 6, (7, 8): 7}
    result = minimum_spanning_tree(g)
    assert sum(g[e] for e in result) == 37
    assert len(result) == 8


def test_input_not_mutated():
    g = {(1, 2): 3, (2, 3): 1, (1, 3): 2}
    copy = dict(g)
    minimum_spanning_tree(g)
    assert g == copy


def test_self_loop_ignored():
    g = {(1, 1): 0, (1, 2): 5}
    assert minimum_spanning_tree(g) == {(1, 2)}


def test_lighter_edge_chosen_over_parallel_path():
    g = {(1, 2): 10, (2, 3): 1, (1, 3): 2}
    assert minimum_spanning_tree(g) == {(2, 3), (1, 3)}
