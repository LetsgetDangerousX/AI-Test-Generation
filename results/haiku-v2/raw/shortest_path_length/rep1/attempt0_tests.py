import pytest

from node import Node
from shortest_path_length import shortest_path_length, get, insert_or_update


def build_graph(edges, extra_nodes=()):
    """Build Node objects and a length_by_edge dict from (src, dst, length) triples.

    Each node gets its own successors list, since Node's default arguments are shared mutable lists.
    """
    nodes = {}

    def ensure(name):
        if name not in nodes:
            nodes[name] = Node(name, successors=[])
        return nodes[name]

    length_by_edge = {}
    for src, dst, length in edges:
        s = ensure(src)
        d = ensure(dst)
        if d not in s.successors:
            s.successors.append(d)
        length_by_edge[s, d] = length
    for name in extra_nodes:
        ensure(name)
    return nodes, length_by_edge


def successor_snapshot(nodes):
    return {name: list(n.successors) for name, n in nodes.items()}


# ---------------------------------------------------------------------------
# shortest_path_length: basic cases
# ---------------------------------------------------------------------------

def test_start_equals_goal_returns_zero():
    nodes, lengths = build_graph([("A", "B", 4)])
    assert shortest_path_length(lengths, nodes["A"], nodes["A"]) == 0


def test_single_isolated_node_start_equals_goal_returns_zero():
    nodes, lengths = build_graph([], extra_nodes=["A"])
    assert shortest_path_length(lengths, nodes["A"], nodes["A"]) == 0


def test_single_edge_returns_its_length():
    nodes, lengths = build_graph([("A", "B", 7)])
    assert shortest_path_length(lengths, nodes["A"], nodes["B"]) == 7


@pytest.mark.parametrize(
    "weights, expected",
    [
        ([1], 1),
        ([2, 3], 5),
        ([5, 1, 1], 7),
        ([10, 20, 30, 40], 100),
    ],
)
def test_chain_sums_edge_lengths(weights, expected):
    edges = [(f"n{i}", f"n{i + 1}", w) for i, w in enumerate(weights)]
    nodes, lengths = build_graph(edges)
    goal = nodes[f"n{len(weights)}"]
    assert shortest_path_length(lengths, nodes["n0"], goal) == expected


def test_long_chain_of_unit_edges():
    edges = [(f"n{i}", f"n{i + 1}", 1) for i in range(50)]
    nodes, lengths = build_graph(edges)
    assert shortest_path_length(lengths, nodes["n0"], nodes["n50"]) == 50


def test_float_lengths_are_summed_exactly():
    nodes, lengths = build_graph([("A", "B", 0.5), ("B", "C", 0.25)])
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 0.75


def test_large_integer_lengths():
    nodes, lengths = build_graph([("A", "B", 10**9), ("B", "C", 10**9)])
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 2 * 10**9


# ---------------------------------------------------------------------------
# shortest_path_length: choosing among paths
# ---------------------------------------------------------------------------

def test_diamond_picks_cheaper_branch():
    # A-B-D = 6, A-C-D = 5
    nodes, lengths = build_graph([
        ("A", "B", 1),
        ("A", "C", 4),
        ("B", "D", 5),
        ("C", "D", 1),
    ])
    assert shortest_path_length(lengths, nodes["A"], nodes["D"]) == 5


def test_two_hop_path_beats_direct_edge():
    # Direct A->C is 10; A->B->C is 1 + 2 = 3.
    nodes, lengths = build_graph([
        ("A", "C", 10),
        ("A", "B", 1),
        ("B", "C", 2),
    ])
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 3


def test_direct_edge_beats_longer_detour():
    # Direct A->C is 2; A->B->C is 5 + 5 = 10.
    nodes, lengths = build_graph([
        ("A", "B", 5),
        ("B", "C", 5),
        ("A", "C", 2),
    ])
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 2


def test_cycle_does_not_prevent_reaching_goal():
    # A->B->A forms a cycle; the path to C is 1 + 4 = 5.
    nodes, lengths = build_graph([
        ("A", "B", 1),
        ("B", "A", 1),
        ("B", "C", 4),
    ])
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 5


def test_start_is_reachable_again_but_result_is_zero_for_start():
    nodes, lengths = build_graph([
        ("A", "B", 5),
        ("B", "A", 1),
    ])
    assert shortest_path_length(lengths, nodes["A"], nodes["A"]) == 0


# ---------------------------------------------------------------------------
# shortest_path_length: unreachable goals and direction
# ---------------------------------------------------------------------------

def test_unreachable_goal_in_disconnected_component_returns_inf():
    nodes, lengths = build_graph([("A", "B", 1), ("C", "D", 1)])
    assert shortest_path_length(lengths, nodes["A"], nodes["D"]) == float("inf")


def test_edges_are_directed():
    nodes, lengths = build_graph([("A", "B", 1)])
    assert shortest_path_length(lengths, nodes["B"], nodes["A"]) == float("inf")


def test_start_without_successors_returns_inf_for_other_goal():
    nodes, lengths = build_graph([("A", "B", 1)], extra_nodes=["C"])
    assert shortest_path_length(lengths, nodes["C"], nodes["B"]) == float("inf")


def test_goal_not_in_graph_returns_inf():
    nodes, lengths = build_graph([("A", "B", 1)])
    outsider = Node("Z", successors=[])
    assert shortest_path_length(lengths, nodes["A"], outsider) == float("inf")


def test_goal_matched_by_identity_not_value():
    # A distinct Node object with the same value as B must not match B.
    nodes, lengths = build_graph([("A", "B", 1)])
    lookalike = Node("B", successors=[])
    assert shortest_path_length(lengths, nodes["A"], lookalike) == float("inf")


# ---------------------------------------------------------------------------
# shortest_path_length: error conditions and side effects
# ---------------------------------------------------------------------------

def test_missing_length_for_successor_edge_raises_key_error():
    a = Node("A", successors=[])
    b = Node("B", successors=[])
    a.successors.append(b)
    with pytest.raises(KeyError):
        shortest_path_length({}, a, b)


def test_does_not_mutate_length_dict():
    nodes, lengths = build_graph([("A", "B", 1), ("B", "C", 2), ("A", "C", 9)])
    snapshot = dict(lengths)
    shortest_path_length(lengths, nodes["A"], nodes["C"])
    assert lengths == snapshot


def test_does_not_mutate_successor_lists():
    nodes, lengths = build_graph([("A", "B", 1), ("B", "C", 2), ("A", "C", 9)])
    before = successor_snapshot(nodes)
    shortest_path_length(lengths, nodes["A"], nodes["C"])
    assert successor_snapshot(nodes) == before


def test_repeated_calls_return_same_result():
    nodes, lengths = build_graph([("A", "B", 1), ("B", "C", 2), ("A", "C", 9)])
    first = shortest_path_length(lengths, nodes["A"], nodes["C"])
    second = shortest_path_length(lengths, nodes["A"], nodes["C"])
    assert first == second == 3


# ---------------------------------------------------------------------------
# get
# ---------------------------------------------------------------------------

def test_get_on_empty_heap_returns_zero():
    assert get([], "x") == 0


@pytest.mark.parametrize(
    "heap, wanted, expected",
    [
        ([(4, "a")], "a", 4),
        ([(4, "a"), (9, "b")], "a", 4),
        ([(4, "a"), (9, "b")], "b", 9),
        ([(4, "a"), (9, "b")], "c", 0),
        ([(4, "a")], "z", 0),
    ],
)
def test_get_returns_distance_or_zero(heap, wanted, expected):
    assert get(heap, wanted) == expected


def test_get_matches_by_identity():
    a = object()
    b = object()
    heap = [(3, a), (6, b)]
    assert get(heap, a) == 3
    assert get(heap, b) == 6
    assert get(heap, object()) == 0


def test_get_does_not_modify_heap():
    heap = [(3, "a"), (6, "b")]
    snapshot = list(heap)
    get(heap, "b")
    assert heap == snapshot


# ---------------------------------------------------------------------------
# insert_or_update
# ---------------------------------------------------------------------------

def test_insert_into_empty_heap_adds_entry_and_returns_none():
    heap = []
    result = insert_or_update(heap, (3, "a"))
    assert result is None
    assert heap == [(3, "a")]


def test_insert_new_node_adds_entry_without_removing_others():
    heap = [(3, "a")]
    result = insert_or_update(heap, (5, "b"))
    assert result is None
    assert len(heap) == 2
    assert sorted(heap) == [(3, "a"), (5, "b")]


def test_update_existing_node_replaces_entry_without_duplicating():
    heap = [(3, "a"), (5, "b")]
    result = insert_or_update(heap, (2, "b"))
    assert result is None
    assert len(heap) == 2
    assert get(heap, "b") == 2
    assert sorted(heap) == [(2, "b"), (3, "a")]


def test_update_only_touches_matching_node():
    heap = [(3, "a"), (5, "b"), (7, "c")]
    insert_or_update(heap, (1, "c"))
    assert len(heap) == 3
    assert get(heap, "a") == 3
    assert get(heap, "b") == 5
    assert get(heap, "c") == 1
    assert sorted(heap) == [(1, "c"), (3, "a"), (5, "b")]


def test_insert_then_update_same_node_keeps_single_entry():
    heap = []
    insert_or_update(heap, (8, "x"))
    insert_or_update(heap, (4, "x"))
    assert len(heap) == 1
    assert heap == [(4, "x")]
