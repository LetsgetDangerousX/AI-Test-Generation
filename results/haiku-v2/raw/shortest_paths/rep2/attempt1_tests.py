import pytest

from shortest_paths import shortest_paths

INF = float('inf')

SPEC_EXAMPLE = {
    ('A', 'B'): 3,
    ('A', 'C'): 3,
    ('A', 'F'): 5,
    ('C', 'B'): -2,
    ('C', 'D'): 7,
    ('C', 'E'): 4,
    ('D', 'E'): -5,
    ('E', 'F'): -1,
}
SPEC_EXPECTED = {'A': 0, 'B': 1, 'C': 3, 'D': 10, 'E': 5, 'F': 4}


# ---------- Spec example ----------

def test_spec_example_exact_values():
    assert shortest_paths('A', SPEC_EXAMPLE) == SPEC_EXPECTED


def test_spec_example_node_set_is_exact():
    assert set(shortest_paths('A', SPEC_EXAMPLE).keys()) == {'A', 'B', 'C', 'D', 'E', 'F'}


def test_spec_example_does_not_mutate_input():
    graph = dict(SPEC_EXAMPLE)
    shortest_paths('A', graph)
    assert graph == SPEC_EXAMPLE


def test_repeated_calls_are_independent():
    first = shortest_paths('A', SPEC_EXAMPLE)
    second = shortest_paths('A', SPEC_EXAMPLE)
    assert first == second == SPEC_EXPECTED
    assert first is not second


def test_spec_example_reversed_insertion_order_same_result():
    reversed_graph = dict(reversed(list(SPEC_EXAMPLE.items())))
    assert shortest_paths('A', reversed_graph) == SPEC_EXPECTED


# ---------- Trivial and edge cases ----------

def test_empty_graph_returns_only_source_with_zero():
    assert shortest_paths('A', {}) == {'A': 0}


def test_single_positive_edge():
    assert shortest_paths('A', {('A', 'B'): 5}) == {'A': 0, 'B': 5}


def test_single_negative_edge():
    assert shortest_paths('A', {('A', 'B'): -5}) == {'A': 0, 'B': -5}


def test_single_zero_weight_edge():
    assert shortest_paths('A', {('A', 'B'): 0}) == {'A': 0, 'B': 0}


def test_self_loop_positive_keeps_source_zero():
    assert shortest_paths('A', {('A', 'A'): 5}) == {'A': 0}


def test_self_loop_zero_keeps_source_zero():
    assert shortest_paths('A', {('A', 'A'): 0}) == {'A': 0}


def test_positive_cycle_does_not_change_distances():
    graph = {('A', 'B'): 1, ('B', 'A'): 1}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1}


def test_zero_weight_cycle():
    graph = {('A', 'B'): 0, ('B', 'A'): 0}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 0}


def test_positive_cycle_back_to_source_keeps_source_zero():
    # Cycle A->B->A has total weight 4 (positive), so source must stay at 0.
    graph = {('A', 'B'): -1, ('B', 'A'): 5}
    assert shortest_paths('A', graph) == {'A': 0, 'B': -1}


def test_negative_edge_into_source_with_zero_cycle_keeps_source_zero():
    # Cycle A->B->A has total weight 0, so source remains 0 and B is 1.
    graph = {('A', 'B'): 1, ('B', 'A'): -1}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1}


def test_source_reachable_only_via_negative_path_is_updated_to_zero_not_less():
    # A->B->A cycle has weight 1 + (-3) = -2 < 0 would be a negative cycle,
    # so use a non-negative cycle variant: total 0 keeps A at exactly 0.
    graph = {('A', 'B'): 2, ('B', 'A'): -2, ('B', 'C'): 1}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 2, 'C': 3}


# ---------- Unreachable nodes ----------

def test_unreachable_nodes_get_infinity():
    graph = {('A', 'B'): 3, ('C', 'D'): 1, ('D', 'C'): 1}
    result = shortest_paths('A', graph)
    assert result == {'A': 0, 'B': 3, 'C': INF, 'D': INF}


def test_unreachable_node_with_negative_cycle_free_component_is_inf():
    graph = {('A', 'B'): 2, ('X', 'Y'): -4, ('Y', 'X'): 1}
    result = shortest_paths('A', graph)
    assert result['A'] == 0
    assert result['B'] == 2
    assert result['X'] == INF
    assert result['Y'] == INF


def test_unreachable_negative_component_does_not_affect_reachable_nodes():
    graph = {('A', 'B'): 4, ('C', 'D'): -100, ('D', 'C'): 1, ('B', 'B'): 0}
    result = shortest_paths('A', graph)
    assert result == {'A': 0, 'B': 4, 'C': INF, 'D': INF}


# ---------- Negative weights ----------

@pytest.mark.parametrize(
    "source, graph, expected",
    [
        ('S', {('S', 'A'): 4, ('S', 'B'): 2, ('B', 'A'): -3}, {'S': 0, 'A': -1, 'B': 2}),
        ('A', {('A', 'B'): 4, ('A', 'C'): 2, ('C', 'B'): -3}, {'A': 0, 'B': -1, 'C': 2}),
        ('A', {('A', 'B'): -2, ('B', 'C'): -2, ('A', 'C'): 1}, {'A': 0, 'B': -2, 'C': -4}),
        ('A', {('A', 'B'): 1, ('B', 'C'): -1, ('C', 'D'): -1}, {'A': 0, 'B': 1, 'C': 0, 'D': -1}),
    ],
)
def test_negative_edges_parametrized(source, graph, expected):
    assert shortest_paths(source, graph) == expected


def test_negative_edge_beats_greedy_choice():
    # Greedy (Dijkstra-like) would settle B at 1 and miss the -5 route via C.
    graph = {('A', 'B'): 1, ('A', 'C'): 2, ('C', 'B'): -5}
    assert shortest_paths('A', graph) == {'A': 0, 'B': -3, 'C': 2}


def test_all_negative_weights_diamond():
    graph = {
        ('S', 'A'): 1,
        ('S', 'B'): 4,
        ('A', 'B'): -2,
        ('B', 'T'): 1,
        ('A', 'T'): 5,
    }
    assert shortest_paths('S', graph) == {'S': 0, 'A': 1, 'B': -1, 'T': 0}


def test_negative_source_edges_do_not_change_source():
    graph = {('A', 'B'): -10, ('B', 'C'): -10}
    assert shortest_paths('A', graph) == {'A': 0, 'B': -10, 'C': -20}


def test_negative_weight_propagates_through_multiple_hops():
    graph = {('A', 'B'): 5, ('B', 'C'): -7, ('C', 'D'): 1, ('D', 'E'): -2}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 5, 'C': -2, 'D': -1, 'E': -3}


def test_shorter_hop_count_path_with_negative_beats_longer_positive_path():
    graph = {('A', 'B'): 10, ('A', 'C'): 1, ('C', 'B'): -20}
    assert shortest_paths('A', graph) == {'A': 0, 'B': -19, 'C': 1}


# ---------- Relaxation-count boundaries ----------

@pytest.mark.parametrize("n", [2, 3, 4, 5, 10, 25])
def test_reversed_chain_of_n_nodes_needs_full_n_minus_one_passes(n):
    # Listing edges in reverse forces one newly settled node per pass,
    # so exactly n-1 passes are required.
    edges = [(i, i + 1) for i in reversed(range(n - 1))]
    graph = {edge: 1 for edge in edges}
    assert shortest_paths(0, graph) == {i: i for i in range(n)}


def test_chain_of_negative_weights_listed_in_reverse():
    edges = [(i, i + 1) for i in reversed(range(5))]
    graph = {edge: -1 for edge in edges}
    assert shortest_paths(0, graph) == {i: -i for i in range(6)}


def test_long_chain_200_nodes_reverse_order():
    n = 200
    edges = [(i, i + 1) for i in reversed(range(n - 1))]
    graph = {edge: 1 for edge in edges}
    result = shortest_paths(0, graph)
    assert len(result) == n
    assert result[0] == 0
    assert result[n - 1] == n - 1
    assert result == {i: i for i in range(n)}


# ---------- Value types and node id types ----------

def test_float_weights_exact():
    graph = {('A', 'B'): 1.5, ('B', 'C'): 2.25}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1.5, 'C': 3.75}


def test_large_integer_weights_exact():
    big = 10 ** 15
    graph = {('A', 'B'): big, ('B', 'C'): -big + 1}
    assert shortest_paths('A', graph) == {'A': 0, 'B': big, 'C': 1}


def test_integer_node_ids():
    graph = {(1, 2): 4, (2, 3): -1, (1, 3): 10}
    assert shortest_paths(1, graph) == {1: 0, 2: 4, 3: 3}


def test_tuple_node_ids():
    graph = {((0, 0), (0, 1)): 2, ((0, 1), (1, 1)): -5}
    assert shortest_paths((0, 0), graph) == {(0, 0): 0, (0, 1): 2, (1, 1): -3}


@pytest.mark.parametrize("source", ["A", 0, (9, 9)])
def test_source_value_is_zero_for_various_id_types(source):
    graph = {(source, 'X'): 7}
    result = shortest_paths(source, graph)
    assert result[source] == 0
    assert result['X'] == 7
