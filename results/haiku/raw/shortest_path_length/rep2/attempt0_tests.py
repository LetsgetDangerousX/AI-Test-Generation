import pytest

from node import Node
from shortest_path_length import shortest_path_length, get, insert_or_update


INF = float("inf")


def make_nodes(*names):
    return {name: Node(value=name, successors=[]) for name in names}


def build_graph(names, edges):
    """Build Node objects and a length_by_edge dict from name-based edges.

    Successor order follows the order of `edges`.
    """
    nodes = make_nodes(*names)
    length_by_edge = {}
    for tail, head, length in edges:
        nodes[tail].successors.append(nodes[head])
        length_by_edge[(nodes[tail], nodes[head])] = length
    return nodes, length_by_edge


def run(names, edges, start, goal):
    nodes, length_by_edge = build_graph(names, edges)
    return shortest_path_length(length_by_edge, nodes[start], nodes[goal])


class RecordingDict(dict):
    """A dict that records every key read via subscription."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.lookups = []

    def __getitem__(self, key):
        self.lookups.append(key)
        return super().__getitem__(key)


# ---------------------------------------------------------------------------
# shortest_path_length: basic cases
# ---------------------------------------------------------------------------

def test_start_equals_goal_returns_zero():
    assert run(["S"], [], "S", "S") == 0


def test_start_equals_goal_with_outgoing_edges_returns_zero():
    assert run(["S", "A"], [("S", "A", 1)], "S", "S") == 0


def test_single_edge_returns_its_length():
    assert run(["S", "G"], [("S", "G", 7)], "S", "G") == 7


def test_two_edge_path_sums_lengths():
    assert run(["S", "M", "G"], [("S", "M", 2), ("M", "G", 3)], "S", "G") == 5


@pytest.mark.parametrize("hops, weight", [(1, 1), (2, 3), (10, 1), (50, 2)])
def test_chain_distance_is_hops_times_weight(hops, weight):
    names = [f"c{i}" for i in range(hops + 1)]
    edges = [(f"c{i}", f"c{i + 1}", weight) for i in range(hops)]
    assert run(names, edges, "c0", f"c{hops}") == hops * weight


def test_float_lengths_are_summed_exactly():
    names = ["S", "A", "G"]
    edges = [("S", "A", 0.5), ("S", "G", 1.0), ("A", "G", 0.25)]
    assert run(names, edges, "S", "G") == 0.75


def test_large_integer_lengths_are_exact():
    names = ["S", "A", "G"]
    edges = [("S", "A", 10**18), ("A", "G", 10**18)]
    assert run(names, edges, "S", "G") == 2 * 10**18


# ---------------------------------------------------------------------------
# shortest_path_length: choosing among paths
# ---------------------------------------------------------------------------

def test_shorter_indirect_path_beats_direct_edge():
    names = ["S", "A", "G"]
    edges = [("S", "G", 5), ("S", "A", 1), ("A", "G", 1)]
    assert run(names, edges, "S", "G") == 2


def test_longer_detour_with_smaller_total_beats_direct_edge():
    names = ["S", "A", "B", "G"]
    edges = [("S", "G", 10), ("S", "A", 1), ("A", "B", 1), ("B", "G", 1)]
    assert run(names, edges, "S", "G") == 3


def test_later_cheaper_path_replaces_tentative_distance():
    names = ["S", "A", "B", "G"]
    edges = [("S", "G", 10), ("S", "A", 1), ("S", "B", 2), ("A", "G", 2)]
    assert run(names, edges, "S", "G") == 3


def test_later_larger_candidate_does_not_overwrite_smaller_distance():
    names = ["S", "A", "G"]
    edges = [("S", "G", 2), ("S", "A", 1), ("A", "G", 5)]
    assert run(names, edges, "S", "G") == 2


def test_diamond_returns_cheaper_branch():
    names = ["S", "A", "B", "G"]
    edges = [("S", "A", 1), ("S", "B", 4), ("A", "G", 5), ("B", "G", 1)]
    assert run(names, edges, "S", "G") == 5


def test_equal_cost_alternative_paths_return_common_value():
    names = ["S", "A", "B", "G"]
    edges = [("S", "A", 1), ("S", "B", 2), ("A", "G", 2), ("B", "G", 1)]
    assert run(names, edges, "S", "G") == 3


# ---------------------------------------------------------------------------
# shortest_path_length: directed graphs and cycles
# ---------------------------------------------------------------------------

def test_edges_are_directed_reverse_direction_is_unreachable():
    names = ["S", "G"]
    edges = [("G", "S", 4)]
    assert run(names, edges, "S", "G") == INF


def test_edges_are_directed_forward_direction_is_reachable():
    names = ["S", "G"]
    edges = [("G", "S", 4)]
    assert run(names, edges, "G", "S") == 4


def test_cycle_back_to_start_does_not_change_result():
    names = ["S", "A", "G"]
    edges = [("S", "A", 1), ("A", "S", 1), ("A", "G", 5)]
    assert run(names, edges, "S", "G") == 6


# ---------------------------------------------------------------------------
# shortest_path_length: unreachable goals
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "names, edges",
    [
        (["S", "G"], []),
        (["S", "A", "G"], [("S", "A", 1)]),
        (["S", "A", "B", "G"], [("S", "A", 1), ("A", "B", 1), ("B", "A", 1)]),
        (["S", "A", "G"], [("S", "A", 1), ("G", "A", 1)]),
    ],
    ids=["isolated_goal", "goal_not_reached", "cycle_without_goal", "goal_only_outgoing"],
)
def test_unreachable_goal_returns_inf(names, edges):
    assert run(names, edges, "S", "G") == INF


# ---------------------------------------------------------------------------
# shortest_path_length: error conditions and input handling
# ---------------------------------------------------------------------------

def test_missing_edge_length_raises_key_error():
    nodes, _ = build_graph(["S", "G"], [("S", "G", 1)])
    with pytest.raises(KeyError):
        shortest_path_length({}, nodes["S"], nodes["G"])


def test_input_dict_is_not_mutated():
    names = ["S", "A", "B", "G"]
    edges = [("S", "A", 1), ("S", "B", 4), ("A", "G", 5), ("B", "G", 1)]
    nodes, length_by_edge = build_graph(names, edges)
    before = dict(length_by_edge)
    shortest_path_length(length_by_edge, nodes["S"], nodes["G"])
    assert length_by_edge == before


def test_successor_lists_are_not_mutated():
    names = ["S", "A", "G"]
    edges = [("S", "A", 1), ("A", "G", 1)]
    nodes, length_by_edge = build_graph(names, edges)
    shortest_path_length(length_by_edge, nodes["S"], nodes["G"])
    assert [n.value for n in nodes["S"].successors] == ["A"]
    assert [n.value for n in nodes["A"].successors] == ["G"]
    assert nodes["G"].successors == []


def test_visited_nodes_are_not_looked_up_again():
    names = ["S", "A", "G"]
    edges = [("S", "A", 1), ("A", "S", 1), ("A", "G", 5)]
    nodes, length_by_edge = build_graph(names, edges)
    recording = RecordingDict(length_by_edge)
    result = shortest_path_length(recording, nodes["S"], nodes["G"])
    assert result == 6
    assert [(t.value, h.value) for t, h in recording.lookups] == [("S", "A"), ("A", "G")]


def test_goal_is_not_expanded_after_being_found():
    names = ["S", "G", "X"]
    edges = [("S", "G", 1), ("G", "X", 1)]
    nodes, length_by_edge = build_graph(names, edges)
    recording = RecordingDict(length_by_edge)
    result = shortest_path_length(recording, nodes["S"], nodes["G"])
    assert result == 1
    assert [(t.value, h.value) for t, h in recording.lookups] == [("S", "G")]


# ---------------------------------------------------------------------------
# get
# ---------------------------------------------------------------------------

def test_get_on_empty_heap_returns_zero():
    a = Node(value="A", successors=[])
    assert get([], a) == 0


def test_get_returns_distance_of_present_nodes():
    a = Node(value="A", successors=[])
    b = Node(value="B", successors=[])
    heap = [(3, a), (5, b)]
    assert get(heap, a) == 3
    assert get(heap, b) == 5


def test_get_absent_node_returns_zero_not_inf():
    a = Node(value="A", successors=[])
    b = Node(value="B", successors=[])
    c = Node(value="C", successors=[])
    heap = [(3, a), (5, b)]
    assert get(heap, c) == 0


def test_get_does_not_modify_heap():
    a = Node(value="A", successors=[])
    b = Node(value="B", successors=[])
    heap = [(3, a), (5, b)]
    snapshot = list(heap)
    get(heap, a)
    get(heap, b)
    assert heap == snapshot


def test_get_distinguishes_distinct_nodes_with_equal_values():
    a = Node(value=1, successors=[])
    b = Node(value=1, successors=[])
    heap = [(4, a)]
    assert get(heap, a) == 4
    assert get(heap, b) == 0


# ---------------------------------------------------------------------------
# insert_or_update
# ---------------------------------------------------------------------------

def test_insert_into_empty_heap_adds_entry_and_returns_none():
    a = Node(value="A", successors=[])
    heap = []
    result = insert_or_update(heap, (4, a))
    assert result is None
    assert heap == [(4, a)]


def test_insert_new_nodes_keeps_minimum_at_root():
    a = Node(value="A", successors=[])
    b = Node(value="B", successors=[])
    c = Node(value="C", successors=[])
    heap = []
    insert_or_update(heap, (5, a))
    insert_or_update(heap, (2, b))
    insert_or_update(heap, (9, c))
    assert len(heap) == 3
    assert heap[0] == (2, b)
    assert get(heap, a) == 5
    assert get(heap, b) == 2
    assert get(heap, c) == 9


def test_insert_existing_node_with_smaller_distance_updates_without_duplicating():
    a = Node(value="A", successors=[])
    b = Node(value="B", successors=[])
    heap = [(5, a), (7, b)]
    insert_or_update(heap, (2, b))
    assert len(heap) == 2
    assert sorted(heap) == [(2, b), (5, a)]
    assert get(heap, b) == 2


def test_insert_existing_node_overwrites_with_given_distance():
    a = Node(value="A", successors=[])
    heap = [(2, a)]
    insert_or_update(heap, (9, a))
    assert heap == [(9, a)]


def test_insert_existing_node_same_distance_keeps_single_entry():
    a = Node(value="A", successors=[])
    heap = [(4, a)]
    insert_or_update(heap, (4, a))
    assert heap == [(4, a)]


def test_insert_existing_node_returns_none():
    a = Node(value="A", successors=[])
    b = Node(value="B", successors=[])
    heap = [(5, a), (7, b)]
    assert insert_or_update(heap, (1, a)) is None
