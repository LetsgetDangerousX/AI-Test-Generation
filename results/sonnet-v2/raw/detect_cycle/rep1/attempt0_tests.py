import pytest

from detect_cycle import detect_cycle
from node import Node


def build_nodes(length, cycle_start=None, node_class=Node):
    """Build a linked list; optionally link the tail back to cycle_start."""
    nodes = [node_class(i) for i in range(length)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    if cycle_start is not None:
        nodes[-1].successor = nodes[cycle_start]
    return nodes


class AlwaysEqualNode(Node):
    def __eq__(self, other):
        return True

    __hash__ = object.__hash__


class FalsyNode(Node):
    def __bool__(self):
        return False


def test_empty_list_is_not_cyclic():
    assert detect_cycle(None) is False


def test_single_node_without_successor_is_not_cyclic():
    assert detect_cycle(Node(1)) is False


def test_single_node_self_loop_is_cyclic():
    node = Node(1)
    node.successor = node
    assert detect_cycle(node) is True


def test_two_node_chain_is_not_cyclic():
    nodes = build_nodes(2)
    assert detect_cycle(nodes[0]) is False


def test_two_node_cycle_is_cyclic():
    nodes = build_nodes(2, cycle_start=0)
    assert detect_cycle(nodes[0]) is True


def test_two_nodes_with_tail_self_loop_is_cyclic():
    nodes = build_nodes(2, cycle_start=1)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("length", list(range(1, 21)) + [100, 101, 10000, 10001])
def test_acyclic_lists_of_various_lengths(length):
    nodes = build_nodes(length)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("length", list(range(1, 21)) + [100, 101, 10000, 10001])
def test_full_cycles_of_various_lengths(length):
    nodes = build_nodes(length, cycle_start=0)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("tail", range(0, 9))
@pytest.mark.parametrize("cycle", range(1, 9))
def test_tail_followed_by_cycle(tail, cycle):
    nodes = build_nodes(tail + cycle, cycle_start=tail)
    assert detect_cycle(nodes[0]) is True


def test_long_tail_with_self_loop_at_end():
    nodes = build_nodes(1000, cycle_start=999)
    assert detect_cycle(nodes[0]) is True


def test_short_tail_with_long_cycle():
    nodes = build_nodes(1000, cycle_start=1)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("start", [0, 1, 2, 3, 4])
def test_starting_from_any_node_of_acyclic_list(start):
    nodes = build_nodes(5)
    assert detect_cycle(nodes[start]) is False


@pytest.mark.parametrize("start", [0, 1, 2, 3, 4, 5])
def test_starting_from_any_node_of_list_with_cycle(start):
    nodes = build_nodes(6, cycle_start=3)
    assert detect_cycle(nodes[start]) is True


@pytest.mark.parametrize("value", [None, 0, 7, "same"])
@pytest.mark.parametrize("length", [2, 3, 4, 7])
def test_duplicate_values_do_not_imply_cycle(value, length):
    nodes = build_nodes(length)
    for node in nodes:
        node.value = value
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("length", [2, 3, 4, 5, 10])
def test_nodes_comparing_equal_are_distinguished_by_identity(length):
    nodes = build_nodes(length, node_class=AlwaysEqualNode)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("length", [1, 2, 3, 6])
def test_falsy_nodes_in_cycle_are_detected(length):
    nodes = build_nodes(length, cycle_start=0, node_class=FalsyNode)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("length", [1, 2, 3, 6])
def test_falsy_nodes_in_acyclic_list(length):
    nodes = build_nodes(length, node_class=FalsyNode)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("cycle_start", [None, 0, 2])
def test_list_is_not_modified(cycle_start):
    nodes = build_nodes(5, cycle_start=cycle_start)
    successors_before = [node.successor for node in nodes]
    values_before = [node.value for node in nodes]

    detect_cycle(nodes[0])

    assert all(
        node.successor is expected
        for node, expected in zip(nodes, successors_before)
    )
    assert [node.value for node in nodes] == values_before


@pytest.mark.parametrize("cycle_start, expected", [(None, False), (0, True)])
def test_repeated_calls_give_same_result(cycle_start, expected):
    nodes = build_nodes(4, cycle_start=cycle_start)
    assert detect_cycle(nodes[0]) is expected
    assert detect_cycle(nodes[0]) is expected


@pytest.mark.parametrize("invalid", [0, 1, "abc", [], object()])
def test_object_without_successor_attribute_raises(invalid):
    with pytest.raises(AttributeError):
        detect_cycle(invalid)


def test_successor_pointing_to_non_node_raises():
    head = Node(1, successor=Node(2, successor=42))
    with pytest.raises(AttributeError):
        detect_cycle(head)
