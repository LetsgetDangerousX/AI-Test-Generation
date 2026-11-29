import pytest

from node import Node
from shortest_path_length import shortest_path_length, get, insert_or_update


class OrderedNode(Node):
    """Node that can be compared, so equal distances can share the heap."""

    def __lt__(self, other):
        return self.value < other.value


def build(edges, extra_nodes=(), node_class=Node):
    names = list(extra_nodes)
    for source, target, _ in edges:
        names.extend([source, target])
    nodes = {name: node_class(name, successors=[]) for name in names}
    lengths = {}
    for source, target, length in edges:
        nodes[source].successors.append(nodes[target])
        lengths[nodes[source], nodes[target]] = length
    return nodes, lengths


def distance(edges, start, goal, extra_nodes=(), node_class=Node):
    nodes, lengths = build(edges, extra_nodes, node_class)
    return shortest_path_length(lengths, nodes[start], nodes[goal])


def test_start_is_goal_without_edges():
    assert distance([], "a", "a", extra_nodes=["a"]) == 0


def test_start_is_goal_with_cycle():
    assert distance([("a", "b", 2), ("b", "a", 3)], "a", "a") == 0


def test_single_edge():
    assert distance([("a", "b", 7)], "a", "b") == 7


def test_edge_direction_is_respected():
    assert distance([("a", "b", 7)], "b", "a") == float("inf")


def test_isolated_goal_is_unreachable():
    assert distance([], "a", "b", extra_nodes=["a", "b"]) == float("inf")


def test_disconnected_components():
    edges = [("a", "b", 1), ("c", "d", 2)]
    assert distance(edges, "a", "d") == float("inf")


def test_unreachable_goal_with_cycle_terminates():
    edges = [("a", "b", 1), ("b", "c", 2), ("c", "a", 4)]
    assert distance(edges, "a", "z", extra_nodes=["z"]) == float("inf")


def test_chain_sums_lengths():
    edges = [("a", "b", 2), ("b", "c", 3), ("c", "d", 5)]
    assert distance(edges, "a", "d") == 10


def test_intermediate_goal_in_chain():
    edges = [("a", "b", 2), ("b", "c", 3), ("c", "d", 5)]
    assert distance(edges, "a", "c") == 5


def test_start_in_middle_of_chain():
    edges = [("a", "b", 2), ("b", "c", 3), ("c", "d", 5)]
    assert distance(edges, "b", "d") == 8


def test_shorter_indirect_path_replaces_direct_estimate():
    edges = [("a", "b", 10), ("a", "c", 1), ("c", "b", 2)]
    assert distance(edges, "a", "b") == 3


def test_longer_indirect_path_does_not_overwrite_estimate():
    edges = [("a", "b", 2), ("a", "c", 1), ("c", "b", 10)]
    assert distance(edges, "a", "b") == 2


def test_greedy_first_step_is_not_chosen_blindly():
    edges = [("a", "b", 1), ("b", "d", 100), ("a", "c", 2), ("c", "d", 3)]
    assert distance(edges, "a", "d") == 5


def test_estimate_decreases_several_times():
    edges = [
        ("a", "d", 20),
        ("a", "b", 1),
        ("b", "d", 10),
        ("b", "c", 2),
        ("c", "d", 3),
    ]
    assert distance(edges, "a", "d") == 6


def test_path_with_more_edges_can_be_shorter():
    edges = [
        ("a", "e", 10),
        ("a", "b", 1),
        ("b", "c", 1),
        ("c", "d", 1),
        ("d", "e", 1),
    ]
    assert distance(edges, "a", "e") == 4


def test_self_loop_is_ignored():
    edges = [("a", "a", 1), ("a", "b", 4)]
    assert distance(edges, "a", "b") == 4


def test_back_edge_to_visited_node():
    edges = [("a", "b", 1), ("b", "a", 1), ("b", "c", 2)]
    assert distance(edges, "a", "c") == 3


def test_float_lengths():
    edges = [("a", "b", 0.5), ("b", "c", 0.25), ("a", "c", 1.0)]
    assert distance(edges, "a", "c") == 0.75


def test_very_small_lengths():
    edges = [("a", "b", 2 ** -30), ("b", "c", 2 ** -30)]
    assert distance(edges, "a", "c") == 2 ** -29


def test_very_large_lengths():
    edges = [("a", "b", 10 ** 18), ("b", "c", 1)]
    assert distance(edges, "a", "c") == 10 ** 18 + 1


def test_long_chain():
    edges = [(i, i + 1, 1) for i in range(300)]
    assert distance(edges, 0, 300) == 300


CLRS_EDGES = [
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


@pytest.mark.parametrize(
    "goal, expected",
    [("s", 0), ("t", 8), ("x", 9), ("y", 5), ("z", 7)],
)
def test_textbook_graph(goal, expected):
    assert distance(CLRS_EDGES, "s", goal) == expected


def test_equal_distances_with_orderable_nodes():
    edges = [("a", "b", 1), ("a", "c", 1), ("b", "d", 2), ("c", "d", 5)]
    assert distance(edges, "a", "d", node_class=OrderedNode) == 3


def test_repeated_calls_do_not_mutate_inputs():
    nodes, lengths = build(CLRS_EDGES)
    original_lengths = dict(lengths)
    original_successors = {k: list(v.successors) for k, v in nodes.items()}

    first = shortest_path_length(lengths, nodes["s"], nodes["x"])
    second = shortest_path_length(lengths, nodes["s"], nodes["x"])

    assert (first, second) == (9, 9)
    assert lengths == original_lengths
    assert {k: v.successors for k, v in nodes.items()} == original_successors


def test_missing_edge_length_raises_key_error():
    target = Node("b", successors=[])
    source = Node("a", successors=[target])
    with pytest.raises(KeyError):
        shortest_path_length({}, source, target)


@pytest.mark.parametrize(
    "wanted, expected",
    [("a", 1), ("b", 4), ("c", 9)],
)
def test_get_returns_distance_of_wanted_node(wanted, expected):
    heap = [(1, "a"), (4, "b"), (9, "c")]
    assert get(heap, wanted) == expected


def test_get_empty_heap_returns_zero():
    assert get([], "a") == 0


def test_get_missing_node_returns_zero():
    assert get([(3, "a")], "b") == 0


def test_get_does_not_modify_heap():
    heap = [(1, "a"), (4, "b")]
    get(heap, "b")
    assert heap == [(1, "a"), (4, "b")]


def test_insert_into_empty_heap():
    heap = []
    result = insert_or_update(heap, (3, "a"))
    assert result is None
    assert heap == [(3, "a")]


def test_insert_smaller_item_moves_to_root():
    heap = [(5, "a")]
    insert_or_update(heap, (2, "b"))
    assert heap == [(2, "b"), (5, "a")]


def test_insert_larger_item_stays_below_root():
    heap = [(2, "a")]
    insert_or_update(heap, (5, "b"))
    assert heap == [(2, "a"), (5, "b")]


@pytest.mark.parametrize("new_distance", [3, 5, 6])
def test_update_replaces_existing_entry_without_duplicating(new_distance):
    heap = [(2, "a"), (5, "b"), (7, "c")]
    result = insert_or_update(heap, (new_distance, "b"))
    assert result is None
    assert heap == [(2, "a"), (new_distance, "b"), (7, "c")]


def test_update_root_entry():
    heap = [(4, "a"), (8, "b")]
    insert_or_update(heap, (1, "a"))
    assert heap == [(1, "a"), (8, "b")]


def test_update_last_entry():
    heap = [(2, "a"), (5, "b"), (7, "c")]
    insert_or_update(heap, (6, "c"))
    assert heap == [(2, "a"), (5, "b"), (6, "c")]
