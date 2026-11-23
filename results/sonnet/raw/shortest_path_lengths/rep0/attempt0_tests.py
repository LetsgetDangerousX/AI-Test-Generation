import pytest
from shortest_path_lengths import shortest_path_lengths

INF = float('inf')


def test_zero_nodes_empty():
    r = shortest_path_lengths(0, {})
    assert dict(r) == {}


def test_single_node():
    r = shortest_path_lengths(1, {})
    assert r[0, 0] == 0


def test_two_nodes_one_edge():
    r = shortest_path_lengths(2, {(0, 1): 5})
    assert r[0, 1] == 5
    assert r[1, 0] == INF
    assert r[0, 0] == 0
    assert r[1, 1] == 0


def test_two_nodes_both_edges():
    r = shortest_path_lengths(2, {(0, 1): 3, (1, 0): 4})
    assert r[0, 1] == 3
    assert r[1, 0] == 4


def test_chain_transitive():
    r = shortest_path_lengths(4, {(0, 1): 1, (1, 2): 2, (2, 3): 3})
    assert r[0, 2] == 3
    assert r[1, 3] == 5
    assert r[0, 3] == 6
    assert r[3, 0] == INF
    assert r[2, 1] == INF


def test_shortcut_vs_direct():
    r = shortest_path_lengths(3, {(0, 2): 10, (0, 1): 2, (1, 2): 3})
    assert r[0, 2] == 5


def test_direct_shorter_than_indirect():
    r = shortest_path_lengths(3, {(0, 2): 4, (0, 1): 2, (1, 2): 3})
    assert r[0, 2] == 4


def test_intermediate_node_highest_index():
    # path must go through node 3 (the last k)
    r = shortest_path_lengths(4, {(0, 3): 1, (3, 1): 1, (0, 1): 100})
    assert r[0, 1] == 2


def test_intermediate_node_lowest_index():
    r = shortest_path_lengths(4, {(1, 0): 1, (0, 2): 1, (1, 2): 100})
    assert r[1, 2] == 2


def test_multiple_intermediates_order():
    # path 3->2->1->0 requires k ordering to compose correctly
    r = shortest_path_lengths(4, {(3, 2): 1, (2, 1): 1, (1, 0): 1})
    assert r[3, 0] == 3
    assert r[3, 1] == 2
    assert r[2, 0] == 2


def test_negative_edge_no_cycle():
    r = shortest_path_lengths(3, {(0, 1): 4, (1, 2): -2, (0, 2): 3})
    assert r[0, 2] == 2
    assert r[1, 2] == -2


def test_negative_edge_used_in_longer_path():
    r = shortest_path_lengths(4, {(0, 1): 5, (1, 2): -3, (2, 3): 1, (0, 3): 10})
    assert r[0, 3] == 3
    assert r[0, 2] == 2


def test_cycle_positive():
    r = shortest_path_lengths(3, {(0, 1): 1, (1, 2): 1, (2, 0): 1})
    assert r[0, 2] == 2
    assert r[2, 1] == 2
    assert r[1, 0] == 2
    assert r[0, 0] == 0


def test_zero_length_edges():
    r = shortest_path_lengths(3, {(0, 1): 0, (1, 2): 0})
    assert r[0, 2] == 0


def test_disconnected_components():
    r = shortest_path_lengths(4, {(0, 1): 1, (2, 3): 1})
    assert r[0, 1] == 1
    assert r[2, 3] == 1
    assert r[0, 2] == INF
    assert r[0, 3] == INF
    assert r[2, 1] == INF


def test_self_loop_positive_ignored():
    r = shortest_path_lengths(2, {(0, 0): 5, (0, 1): 1})
    assert r[0, 0] == 0
    assert r[0, 1] == 1


def test_self_loop_zero():
    r = shortest_path_lengths(1, {(0, 0): 0})
    assert r[0, 0] == 0


def test_complete_graph_all_pairs():
    edges = {(i, j): 10 for i in range(3) for j in range(3) if i != j}
    edges[(0, 1)] = 1
    edges[(1, 2)] = 1
    r = shortest_path_lengths(3, edges)
    assert r[0, 2] == 2
    assert r[2, 0] == 10
    assert r[1, 0] == 10
    assert r[2, 1] == 10


def test_all_pairs_keys_present():
    n = 4
    r = shortest_path_lengths(n, {(0, 1): 1})
    for i in range(n):
        for j in range(n):
            assert (i, j) in r


def test_diagonal_zero_all():
    r = shortest_path_lengths(5, {(0, 1): 2, (1, 0): 2})
    for i in range(5):
        assert r[i, i] == 0


def test_float_lengths():
    r = shortest_path_lengths(3, {(0, 1): 0.5, (1, 2): 0.25})
    assert r[0, 2] == 0.75


def test_input_not_mutated():
    edges = {(0, 1): 1, (1, 2): 1}
    shortest_path_lengths(3, edges)
    assert edges == {(0, 1): 1, (1, 2): 1}


def test_classic_graph():
    edges = {
        (0, 1): 3, (0, 2): 8, (0, 4): -4,
        (1, 3): 1, (1, 4): 7,
        (2, 1): 4,
        (3, 0): 2, (3, 2): -5,
        (4, 3): 6,
    }
    r = shortest_path_lengths(5, edges)
    expected = [
        [0, 1, -3, 2, -4],
        [3, 0, -4, 1, -1],
        [7, 4, 0, 5, 3],
        [2, -1, -5, 0, -2],
        [8, 5, 1, 6, 0],
    ]
    for i in range(5):
        for j in range(5):
            assert r[i, j] == expected[i][j], (i, j)
