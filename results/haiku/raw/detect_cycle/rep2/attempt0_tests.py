import pytest

from detect_cycle import detect_cycle
from node import Node


def build_list(length, cycle_to=None):
    """Build a singly linked list of `length` nodes.

    If `cycle_to` is given, the last node's successor points back to the
    node at that index, forming a cycle.
    """
    nodes = [Node(i) for i in range(length)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    if cycle_to is not None:
        nodes[-1].successor = nodes[cycle_to]
    return nodes


def head_of(length, cycle_to=None):
    return build_list(length, cycle_to)[0]


# --- Empty and trivial inputs -------------------------------------------------

def test_none_head_is_not_cyclic():
    assert detect_cycle(None) is False


def test_single_node_without_successor_is_not_cyclic():
    assert detect_cycle(Node("only")) is False


def test_single_node_self_loop_is_cyclic():
    node = Node("loop")
    node.successor = node
    assert detect_cycle(node) is True


def test_two_node_linear_list_is_not_cyclic():
    nodes = build_list(2)
    assert detect_cycle(nodes[0]) is False


def test_two_node_cycle_is_cyclic():
    nodes = build_list(2, cycle_to=0)
    assert detect_cycle(nodes[0]) is True


def test_three_node_linear_list_is_not_cyclic():
    nodes = build_list(3)
    assert detect_cycle(nodes[0]) is False


def test_three_node_cycle_back_to_head_is_cyclic():
    nodes = build_list(3, cycle_to=0)
    assert detect_cycle(nodes[0]) is True


# --- Parametrized linear and cyclic structures ---------------------------------

@pytest.mark.parametrize("length", list(range(1, 21)))
def test_linear_lists_of_various_lengths_are_not_cyclic(length):
    assert detect_cycle(head_of(length)) is False


@pytest.mark.parametrize(
    "length,cycle_to",
    [(n, k) for n in range(1, 13) for k in range(n)],
)
def test_cycle_of_any_entry_point_is_detected(length, cycle_to):
    assert detect_cycle(head_of(length, cycle_to=cycle_to)) is True


@pytest.mark.parametrize("length", [2, 3, 4, 5, 10, 11])
def test_cycle_detected_when_head_is_outside_cycle(length):
    # Tail of length 1 (head) leading into a cycle starting at index 1.
    nodes = build_list(length, cycle_to=1)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("length", [2, 4, 6, 8])
def test_even_length_cycle_is_detected(length):
    assert detect_cycle(head_of(length, cycle_to=0)) is True


@pytest.mark.parametrize("length", [3, 5, 7, 9])
def test_odd_length_cycle_is_detected(length):
    assert detect_cycle(head_of(length, cycle_to=0)) is True


# --- Larger inputs ------------------------------------------------------------

def test_long_linear_list_is_not_cyclic():
    assert detect_cycle(head_of(10_000)) is False


def test_long_cycle_back_to_head_is_detected():
    assert detect_cycle(head_of(10_000, cycle_to=0)) is True


def test_long_cycle_entered_from_middle_is_detected():
    assert detect_cycle(head_of(10_000, cycle_to=5_000)) is True


def test_long_cycle_entered_from_near_tail_is_detected():
    assert detect_cycle(head_of(10_000, cycle_to=9_998)) is True


# --- Value semantics: identity, not equality ----------------------------------

def test_equal_values_without_cycle_are_not_cyclic():
    nodes = [Node(0) for _ in range(5)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    assert detect_cycle(nodes[0]) is False


def test_equal_values_with_cycle_are_cyclic():
    nodes = [Node(0) for _ in range(5)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    nodes[-1].successor = nodes[2]
    assert detect_cycle(nodes[0]) is True


def test_none_values_do_not_affect_result():
    nodes = [Node(None) for _ in range(4)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    assert detect_cycle(nodes[0]) is False
    nodes[-1].successor = nodes[1]
    assert detect_cycle(nodes[0]) is True


# --- Reachability ------------------------------------------------------------

def test_cycle_unreachable_from_head_is_not_detected():
    head = Node("head")
    cyc_a = Node("a")
    cyc_b = Node("b")
    cyc_a.successor = cyc_b
    cyc_b.successor = cyc_a
    assert detect_cycle(head) is False


def test_head_with_no_successor_next_to_cycle_is_not_detected():
    head = Node("head")
    island = build_list(3, cycle_to=0)[0]
    head.successor = None
    assert detect_cycle(head) is False
    assert detect_cycle(island) is True


# --- Non-mutation, determinism, and return type --------------------------------

def test_cyclic_input_is_not_mutated():
    nodes = build_list(6, cycle_to=2)
    before = [id(n.successor) for n in nodes]
    detect_cycle(nodes[0])
    after = [id(n.successor) for n in nodes]
    assert before == after


def test_acyclic_input_is_not_mutated():
    nodes = build_list(6)
    before = [id(n.successor) for n in nodes]
    detect_cycle(nodes[0])
    after = [id(n.successor) for n in nodes]
    assert before == after


def test_repeated_calls_give_same_result():
    nodes = build_list(7, cycle_to=3)
    results = [detect_cycle(nodes[0]) for _ in range(5)]
    assert results == [True] * 5


def test_independent_lists_do_not_interfere():
    cyclic = build_list(5, cycle_to=1)
    acyclic = build_list(5)
    assert detect_cycle(cyclic[0]) is True
    assert detect_cycle(acyclic[0]) is False
    assert detect_cycle(cyclic[0]) is True


@pytest.mark.parametrize(
    "head",
    [None, Node("x"), build_list(4)[0], build_list(4, cycle_to=2)[0]],
)
def test_return_value_is_strictly_bool(head):
    assert isinstance(detect_cycle(head), bool)


# --- Error conditions ----------------------------------------------------------

@pytest.mark.parametrize("bad_input", [5, "abc", object(), 0.0])
def test_non_node_input_raises_attribute_error(bad_input):
    with pytest.raises(AttributeError):
        detect_cycle(bad_input)
