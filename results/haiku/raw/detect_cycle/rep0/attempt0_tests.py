import pytest

from detect_cycle import detect_cycle
from node import Node


def make_chain(length):
    """Return a list of `length` fresh nodes linked in order, last one ending in None."""
    nodes = [Node(i) for i in range(length)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    return nodes


def link_tail_to(nodes, target_index):
    """Make the last node point back to nodes[target_index], creating a cycle."""
    nodes[-1].successor = nodes[target_index]
    return nodes


# ---------------------------------------------------------------------------
# Empty and trivial inputs
# ---------------------------------------------------------------------------

def test_none_input_returns_false():
    assert detect_cycle(None) is False


def test_single_node_without_successor_is_acyclic():
    node = Node("only")
    assert detect_cycle(node) is False


def test_single_node_self_loop_is_cyclic():
    node = Node("loop")
    node.successor = node
    assert detect_cycle(node) is True


def test_two_nodes_acyclic():
    nodes = make_chain(2)
    assert detect_cycle(nodes[0]) is False


def test_two_nodes_cycle_back_to_head():
    nodes = link_tail_to(make_chain(2), 0)
    assert detect_cycle(nodes[0]) is True


def test_two_nodes_cycle_back_to_self_on_tail():
    nodes = make_chain(2)
    nodes[1].successor = nodes[1]
    assert detect_cycle(nodes[0]) is True


def test_non_node_input_raises_attribute_error():
    # The implementation reads `.successor` from the input, so an object
    # without that attribute is an error condition.
    with pytest.raises(AttributeError):
        detect_cycle(5)


# ---------------------------------------------------------------------------
# Acyclic lists
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("length", list(range(1, 21)))
def test_acyclic_chains_of_various_lengths(length):
    nodes = make_chain(length)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("start_index", [0, 1, 2, 3, 4])
def test_acyclic_chain_called_from_interior_node(start_index):
    nodes = make_chain(5)
    assert detect_cycle(nodes[start_index]) is False


def test_acyclic_list_with_equal_values_is_not_a_cycle():
    # Identical values on distinct nodes must not be mistaken for a cycle.
    nodes = [Node(1) for _ in range(6)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    assert detect_cycle(nodes[0]) is False


def test_acyclic_large_list():
    nodes = make_chain(10000)
    assert detect_cycle(nodes[0]) is False


# ---------------------------------------------------------------------------
# Cyclic lists: whole list is a cycle (head is on the cycle)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("length", list(range(1, 16)))
def test_cycle_back_to_head_of_various_lengths(length):
    nodes = link_tail_to(make_chain(length), 0)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("length", list(range(1, 16)))
def test_cycle_called_from_interior_node_of_cycle(length):
    nodes = link_tail_to(make_chain(length), 0)
    assert detect_cycle(nodes[-1]) is True


# ---------------------------------------------------------------------------
# Cyclic lists: tail leading into a cycle (head not necessarily on the cycle)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("tail", list(range(0, 9)))
@pytest.mark.parametrize("cycle_len", list(range(1, 7)))
def test_tail_leading_into_cycle(tail, cycle_len):
    total = tail + cycle_len
    nodes = make_chain(total)
    link_tail_to(nodes, tail)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("tail", [1, 2, 5, 10])
def test_cycle_not_containing_head_is_detected(tail):
    nodes = make_chain(tail + 3)
    link_tail_to(nodes, tail)
    assert detect_cycle(nodes[0]) is True


def test_self_loop_at_end_of_tail():
    nodes = make_chain(6)
    nodes[-1].successor = nodes[-1]
    assert detect_cycle(nodes[0]) is True


def test_self_loop_in_middle_of_list():
    nodes = make_chain(6)
    nodes[3].successor = nodes[3]
    assert detect_cycle(nodes[0]) is True


def test_cycle_of_length_two_in_middle_of_list():
    nodes = make_chain(6)
    nodes[4].successor = nodes[2]
    assert detect_cycle(nodes[0]) is True


# ---------------------------------------------------------------------------
# Boundary and structural checks
# ---------------------------------------------------------------------------

def test_long_cycle_back_to_head_large():
    nodes = link_tail_to(make_chain(10000), 0)
    assert detect_cycle(nodes[0]) is True


def test_long_tail_into_long_cycle():
    nodes = make_chain(8000)
    link_tail_to(nodes, 4000)
    assert detect_cycle(nodes[0]) is True


def test_cycle_detection_does_not_modify_structure():
    nodes = link_tail_to(make_chain(7), 2)
    before = [id(n.successor) for n in nodes]
    detect_cycle(nodes[0])
    after = [id(n.successor) for n in nodes]
    assert before == after


def test_repeated_calls_give_same_result():
    cyclic = link_tail_to(make_chain(5), 1)
    acyclic = make_chain(5)
    for _ in range(3):
        assert detect_cycle(cyclic[0]) is True
        assert detect_cycle(acyclic[0]) is False


def test_cyclic_and_acyclic_lists_are_independent():
    cyclic = link_tail_to(make_chain(4), 0)
    acyclic = make_chain(4)
    assert detect_cycle(cyclic[0]) is True
    assert detect_cycle(acyclic[0]) is False
    assert detect_cycle(cyclic[0]) is True
