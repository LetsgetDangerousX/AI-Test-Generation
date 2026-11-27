import heapq

import pytest

from node import Node
from shortest_path_length import shortest_path_length, get, insert_or_update


class OrderedNode(Node):
    """Node that can break ties inside the heap."""

    def __lt__(self, other):
        return self.value < other.value


def build_graph(names, edges):
    nodes = {name: OrderedNode(name, successors=[]) for name in names}
    length_by_edge = {}
    for source, target, length in edges:
        nodes[source].successors.append(nodes[target])
        length_by_edge[nodes[source], nodes[target]] = length
    return nodes, length_by_edge


def distance_between(names, edges, start, goal):
    nodes, lengths = build_graph(names, edges)
    return shortest_path_length(lengths, nodes[start], nodes[goal])


def test_start_equals_goal_without_edges():
    assert distance_between("s", [], "s", "s") == 0


def test_start_equals_goal_with_outgoing_cycle():
    edges = [("s", "a", 2), ("a", "s", 3)]
    assert distance_between("sa", edges, "s", "s") == 0


def test_single_edge():
    assert distance_between("sg", [("s", "g", 7)], "s", "g") == 7


def test_plain_node_objects():
    goal = Node("g", successors=[])
    middle = Node("m", successors=[goal])
    start = Node("s", successors=[middle])
    lengths = {(start, middle): 2, (middle, goal): 3}
    assert shortest_path_length(lengths, start, goal) == 5


def test_no_edges_goal_unreachable():
    assert distance_between("sg", [], "s", "g") == float("inf")


def test_edge_direction_is_respected():
    assert distance_between("sg", [("g", "s", 1)], "s", "g") == float("inf")


def test_unreachable_goal_with_cycle_terminates():
    edges = [("s", "a", 1), ("a", "b", 2), ("b", "s", 4), ("g", "s", 1)]
    assert distance_between("sabg", edges, "s", "g") == float("inf")


def test_asymmetric_lengths_forward():
    edges = [("a", "b", 3), ("b", "a", 8)]
    assert distance_between("ab", edges, "a", "b") == 3


def test_asymmetric_lengths_backward():
    edges = [("a", "b", 3), ("b", "a", 8)]
    assert distance_between("ab", edges, "b", "a") == 8


def test_self_loop_is_ignored():
    edges = [("s", "s", 1), ("s", "g", 5)]
    assert distance_between("sg", edges, "s", "g") == 5


def test_indirect_path_beats_direct_edge():
    edges = [("s", "g", 10), ("s", "a", 1), ("a", "g", 2)]
    assert distance_between("sag", edges, "s", "g") == 3


def test_direct_edge_not_overwritten_by_longer_path():
    edges = [("s", "g", 5), ("s", "a", 1), ("a", "g", 10)]
    assert distance_between("sag", edges, "s", "g") == 5


def test_greedy_first_edge_is_not_optimal():
    edges = [("s", "a", 1), ("s", "b", 4), ("a", "g", 10), ("b", "g", 1)]
    assert distance_between("sabg", edges, "s", "g") == 5


def test_tentative_distance_improved_twice():
    edges = [
        ("s", "g", 10),
        ("s", "a", 1),
        ("a", "g", 7),
        ("a", "b", 1),
        ("b", "g", 2),
    ]
    assert distance_between("sabg", edges, "s", "g") == 4


def test_more_edges_can_be_shorter():
    edges = [
        ("s", "g", 10),
        ("s", "a", 1),
        ("a", "b", 2),
        ("b", "c", 3),
        ("c", "g", 1),
    ]
    assert distance_between("sabcg", edges, "s", "g") == 7


def test_equal_length_paths():
    edges = [("s", "a", 1), ("s", "b", 1), ("a", "g", 1), ("b", "g", 1)]
    assert distance_between("sabg", edges, "s", "g") == 2


def test_dead_end_branch():
    edges = [("s", "a", 1), ("s", "g", 9)]
    assert distance_between("sag", edges, "s", "g") == 9


@pytest.mark.parametrize(
    "goal, expected",
    [("s", 0), ("y", 5), ("z", 7), ("t", 8), ("x", 9)],
)
def test_textbook_graph(goal, expected):
    edges = [
        ("s", "t", 10),
        ("s", "y", 5),
        ("t", "x", 1),
        ("t", "y", 2),
        ("y", "t", 3),
        ("y", "x", 9),
        ("y", "z", 2),
        ("x", "z", 4),
        ("z", "x", 6),
        ("z", "s", 7),
    ]
    assert distance_between("styxz", edges, "s", goal) == expected


@pytest.mark.parametrize(
    "first, second, expected",
    [
        (0.5, 0.25, 0.75),
        (10**12, 10**12, 2 * 10**12),
        (2**-30, 2**-30, 2**-29),
    ],
)
def test_numeric_extremes(first, second, expected):
    edges = [("s", "a", first), ("a", "g", second)]
    assert distance_between("sag", edges, "s", "g") == expected


def test_long_chain():
    names = list(range(60))
    edges = [(i, i + 1, i + 1) for i in range(59)]
    assert distance_between(names, edges, 0, 59) == 1770


def test_inputs_are_not_mutated():
    nodes, lengths = build_graph(
        "sag", [("s", "g", 10), ("s", "a", 1), ("a", "g", 2)]
    )
    original_lengths = dict(lengths)
    original_successors = {k: list(v.successors) for k, v in nodes.items()}
    shortest_path_length(lengths, nodes["s"], nodes["g"])
    assert lengths == original_lengths
    assert {k: v.successors for k, v in nodes.items()} == original_successors


@pytest.mark.parametrize(
    "wanted, expected",
    [("a", 1), ("b", 4), ("c", 9), ("missing", 0)],
)
def test_get(wanted, expected):
    heap = [(1, "a"), (4, "b"), (9, "c")]
    assert get(heap, wanted) == expected


def test_get_empty_heap():
    assert get([], "a") == 0


def test_get_returns_first_match():
    assert get([(2, "a"), (6, "a")], "a") == 2


def test_get_compares_by_equality():
    stored = tuple([1, 2])
    wanted = tuple([1, 2])
    assert get([(3, stored)], wanted) == 3


def test_insert_into_empty_heap():
    heap = []
    assert insert_or_update(heap, (3, "a")) is None
    assert heap == [(3, "a")]


def test_insert_new_node_keeps_heap_order():
    heap = [(2, "a"), (5, "b")]
    insert_or_update(heap, (1, "c"))
    assert len(heap) == 3
    assert [heapq.heappop(heap) for _ in range(3)] == [
        (1, "c"),
        (2, "a"),
        (5, "b"),
    ]


def test_update_existing_node_in_place():
    heap = [(1, "a"), (5, "b"), (7, "c")]
    assert insert_or_update(heap, (3, "b")) is None
    assert heap == [(1, "a"), (3, "b"), (7, "c")]


def test_update_last_entry():
    heap = [(1, "a"), (5, "b"), (7, "c")]
    insert_or_update(heap, (6, "c"))
    assert heap == [(1, "a"), (5, "b"), (6, "c")]


def test_update_only_first_matching_entry():
    heap = [(1, "a"), (5, "a")]
    insert_or_update(heap, (0, "a"))
    assert heap == [(0, "a"), (5, "a")]
