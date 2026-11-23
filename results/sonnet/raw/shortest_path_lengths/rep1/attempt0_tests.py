import math

import pytest

from shortest_path_lengths import shortest_path_lengths

INF = math.inf


def test_zero_nodes_gives_empty_result():
    assert len(shortest_path_lengths(0, {})) == 0


def test_single_node():
    res = shortest_path_lengths(1, {})
    assert dict(res) == {(0, 0): 0}


@pytest.mark.parametrize("n", [2, 3, 5])
def test_no_edges_diagonal_zero_others_inf(n):
    res = shortest_path_lengths(n, {})
    assert len(res) == n * n
    for i in range(n):
        for j in range(n):
            assert res[i, j] == (0 if i == j else INF)


def test_single_edge_is_directed():
    res = shortest_path_lengths(2, {(0, 1): 7})
    assert res[0, 1] == 7
    assert res[1, 0] == INF
    assert res[0, 0] == 0
    assert res[1, 1] == 0


def test_chain():
    res = shortest_path_lengths(3, {(0, 1): 1, (1, 2): 2})
    assert res[0, 2] == 3
    assert res[0, 1] == 1
    assert res[1, 2] == 2
    assert res[2, 0] == INF
    assert res[1, 0] == INF
    assert res[2, 1] == INF


def test_indirect_shorter_than_direct():
    res = shortest_path_lengths(3, {(0, 2): 10, (0, 1): 1, (1, 2): 2})
    assert res[0, 2] == 3


def test_direct_shorter_than_indirect():
    res = shortest_path_lengths(3, {(0, 2): 2, (0, 1): 3, (1, 2): 2})
    assert res[0, 2] == 2


def test_chain_with_descending_labels():
    edges = {(4, 3): 1, (3, 2): 1, (2, 1): 1, (1, 0): 1}
    res = shortest_path_lengths(5, edges)
    assert res[4, 0] == 4
    assert res[3, 0] == 3
    assert res[4, 1] == 3
    assert res[0, 4] == INF


def test_chain_with_scrambled_labels():
    # 2 -> 0 -> 3 -> 1
    edges = {(2, 0): 2, (0, 3): 3, (3, 1): 4}
    res = shortest_path_lengths(4, edges)
    assert res[2, 3] == 5
    assert res[0, 1] == 7
    assert res[2, 1] == 9
    assert res[1, 2] == INF


def test_cycle_all_pairs():
    edges = {(0, 1): 1, (1, 2): 2, (2, 0): 3}
    res = shortest_path_lengths(3, edges)
    expected = {
        (0, 0): 0, (0, 1): 1, (0, 2): 3,
        (1, 0): 5, (1, 1): 0, (1, 2): 2,
        (2, 0): 3, (2, 1): 4, (2, 2): 0,
    }
    assert dict(res) == expected


def test_negative_edge_no_negative_cycle():
    edges = {(0, 1): 4, (1, 2): -3, (0, 2): 2}
    res = shortest_path_lengths(3, edges)
    assert res[0, 2] == 1
    assert res[1, 2] == -3
    assert res[0, 1] == 4


def test_negative_edge_chain_multiple_hops():
    edges = {(0, 1): 5, (1, 2): -2, (2, 3): -1}
    res = shortest_path_lengths(4, edges)
    assert res[0, 3] == 2
    assert res[1, 3] == -3
    assert res[0, 2] == 3


def test_disconnected_components():
    edges = {(0, 1): 1, (2, 3): 2}
    res = shortest_path_lengths(4, edges)
    assert res[0, 1] == 1
    assert res[2, 3] == 2
    for a, b in [(0, 2), (0, 3), (1, 2), (1, 3), (2, 0), (3, 0), (2, 1), (3, 1), (1, 0), (3, 2)]:
        assert res[a, b] == INF


def test_zero_length_edges():
    res = shortest_path_lengths(3, {(0, 1): 0, (1, 2): 0})
    assert res[0, 2] == 0
    assert res[2, 0] == INF


def test_float_lengths():
    res = shortest_path_lengths(3, {(0, 1): 0.5, (1, 2): 0.25, (0, 2): 1.0})
    assert res[0, 2] == 0.75


def test_full_matrix_four_nodes():
    edges = {(0, 1): 5, (1, 2): 3, (2, 3): 1, (0, 3): 10, (3, 1): 2}
    res = shortest_path_lengths(4, edges)
    expected = {
        (0, 0): 0, (0, 1): 5, (0, 2): 8, (0, 3): 9,
        (1, 0): INF, (1, 1): 0, (1, 2): 3, (1, 3): 4,
        (2, 0): INF, (2, 1): 3, (2, 2): 0, (2, 3): 1,
        (3, 0): INF, (3, 1): 2, (3, 2): 5, (3, 3): 0,
    }
    assert dict(res) == expected


def test_bidirectional_edges_different_lengths():
    res = shortest_path_lengths(2, {(0, 1): 1, (1, 0): 9})
    assert res[0, 1] == 1
    assert res[1, 0] == 9


def test_path_uses_highest_numbered_intermediate():
    # only route 0 -> 4 -> 1 -> 3 -> 2 uses intermediates in mixed order
    edges = {(0, 4): 1, (4, 1): 1, (1, 3): 1, (3, 2): 1}
    res = shortest_path_lengths(5, edges)
    assert res[0, 2] == 4
    assert res[0, 3] == 3
    assert res[4, 2] == 3


def test_input_not_mutated():
    edges = {(0, 1): 1, (1, 2): 2}
    shortest_path_lengths(3, edges)
    assert edges == {(0, 1): 1, (1, 2): 2}


def test_result_has_all_pairs():
    res = shortest_path_lengths(4, {(0, 1): 1})
    assert set(res.keys()) == {(i, j) for i in range(4) for j in range(4)}
