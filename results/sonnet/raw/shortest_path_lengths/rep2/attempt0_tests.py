import math
import pytest

from shortest_path_lengths import shortest_path_lengths

INF = math.inf


def full(n, edges):
    res = shortest_path_lengths(n, edges)
    return {(i, j): res[i, j] for i in range(n) for j in range(n)}


def test_zero_nodes_empty():
    res = shortest_path_lengths(0, {})
    assert len(res) == 0


def test_single_node():
    assert full(1, {}) == {(0, 0): 0}


def test_two_nodes_no_edges():
    assert full(2, {}) == {(0, 0): 0, (1, 1): 0, (0, 1): INF, (1, 0): INF}


def test_two_nodes_one_directed_edge():
    assert full(2, {(0, 1): 7}) == {(0, 0): 0, (1, 1): 0, (0, 1): 7, (1, 0): INF}


def test_two_nodes_both_directions_asymmetric():
    assert full(2, {(0, 1): 3, (1, 0): 8}) == {
        (0, 0): 0, (1, 1): 0, (0, 1): 3, (1, 0): 8}


def test_diamond_graph_full_matrix():
    edges = {(0, 1): 1, (0, 2): 5, (1, 2): 1, (2, 3): 1, (1, 3): 10}
    expected = {(i, j): INF for i in range(4) for j in range(4)}
    for i in range(4):
        expected[i, i] = 0
    expected.update({(0, 1): 1, (0, 2): 2, (0, 3): 3,
                     (1, 2): 1, (1, 3): 2, (2, 3): 1})
    assert full(4, edges) == expected


def test_shortcut_beats_direct_edge():
    res = full(3, {(0, 1): 10, (0, 2): 1, (2, 1): 2})
    assert res[0, 1] == 3
    assert res[0, 2] == 1
    assert res[2, 1] == 2
    assert res[1, 0] == INF


def test_direct_edge_kept_when_shorter():
    res = full(3, {(0, 1): 2, (0, 2): 1, (2, 1): 5})
    assert res[0, 1] == 2


def test_reversed_id_chain_requires_correct_order():
    edges = {(0, 4): 1, (4, 3): 1, (3, 2): 1, (2, 1): 1}
    res = full(5, edges)
    assert res[0, 1] == 4
    assert res[0, 2] == 3
    assert res[0, 3] == 2
    assert res[0, 4] == 1
    assert res[4, 1] == 3
    assert res[3, 1] == 2
    assert res[1, 0] == INF
    assert res[1, 2] == INF


def test_forward_chain():
    edges = {(0, 1): 2, (1, 2): 3, (2, 3): 4}
    res = full(4, edges)
    assert res[0, 3] == 9
    assert res[0, 2] == 5
    assert res[1, 3] == 7
    assert res[3, 0] == INF


def test_unreachable_nodes_are_inf():
    res = full(4, {(0, 1): 1, (2, 3): 1})
    assert res[0, 2] == INF
    assert res[0, 3] == INF
    assert res[1, 0] == INF
    assert res[2, 3] == 1
    assert res[3, 2] == INF


def test_diagonal_zero_without_cycles():
    res = full(4, {(0, 1): 1, (1, 2): 1})
    for i in range(4):
        assert res[i, i] == 0


def test_positive_cycle_diagonal_stays_zero():
    res = full(3, {(0, 1): 1, (1, 2): 1, (2, 0): 1})
    for i in range(3):
        assert res[i, i] == 0
    assert res[0, 2] == 2
    assert res[2, 1] == 2
    assert res[1, 0] == 2


def test_negative_edge_no_cycle():
    res = full(3, {(0, 1): 4, (1, 2): -2, (0, 2): 3})
    assert res[0, 2] == 2
    assert res[1, 2] == -2
    assert res[0, 1] == 4


def test_negative_edge_chain_sum():
    res = full(4, {(0, 1): -1, (1, 2): -2, (2, 3): -3})
    assert res[0, 3] == -6
    assert res[1, 3] == -5
    assert res[0, 2] == -3


def test_zero_length_edges():
    res = full(3, {(0, 1): 0, (1, 2): 0})
    assert res[0, 2] == 0
    assert res[2, 0] == INF


def test_float_lengths():
    res = full(3, {(0, 1): 0.5, (1, 2): 0.25})
    assert res[0, 2] == 0.75


def test_complete_graph_uniform():
    n = 4
    edges = {(i, j): 1 for i in range(n) for j in range(n) if i != j}
    res = full(n, edges)
    for i in range(n):
        for j in range(n):
            assert res[i, j] == (0 if i == j else 1)


def test_multiple_intermediate_hops_best_route():
    edges = {(0, 1): 1, (1, 2): 1, (2, 3): 1, (3, 4): 1, (0, 4): 100,
             (0, 3): 10}
    res = full(5, edges)
    assert res[0, 4] == 4
    assert res[0, 3] == 3


def test_input_not_mutated():
    edges = {(0, 1): 1, (1, 2): 1}
    shortest_path_lengths(3, edges)
    assert edges == {(0, 1): 1, (1, 2): 1}


def test_all_pairs_present_in_result():
    res = shortest_path_lengths(3, {(0, 1): 1})
    for i in range(3):
        for j in range(3):
            assert (i, j) in res


def test_edge_between_last_nodes():
    res = full(5, {(3, 4): 2, (4, 3): 6})
    assert res[3, 4] == 2
    assert res[4, 3] == 6
    assert res[0, 4] == INF
    assert res[4, 0] == INF
