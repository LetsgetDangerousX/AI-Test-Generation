import pytest

from detect_cycle import detect_cycle
from node import Node


def make_chain(count):
    """Build a straight acyclic chain of `count` nodes and return them in order."""
    nodes = [Node(i) for i in range(count)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    return nodes


def make_tail_and_cycle(tail, cycle_len):
    """Build `tail` nodes followed by a cycle of `cycle_len` nodes.

    The last node points back to the first node of the cycle, so the
    cycle starts at index `tail`.
    """
    nodes = make_chain(tail + cycle_len)
    nodes[-1].successor = nodes[tail]
    return nodes


# ---------------------------------------------------------------------------
# Error / degenerate inputs
# ---------------------------------------------------------------------------

def test_none_head_returns_false():
    assert detect_cycle(None) is False


def test_single_node_without_successor_returns_false():
    assert detect_cycle(Node("only")) is False


def test_result_is_exact_bool_type_for_acyclic():
    result = detect_cycle(make_chain(3)[0])
    assert isinstance(result, bool)
    assert result is False


def test_result_is_exact_bool_type_for_cyclic():
    nodes = make_tail_and_cycle(0, 2)
    result = detect_cycle(nodes[0])
    assert isinstance(result, bool)
    assert result is True


# ---------------------------------------------------------------------------
# Acyclic lists
# ---------------------------------------------------------------------------

def test_two_node_chain_returns_false():
    nodes = make_chain(2)
    assert detect_cycle(nodes[0]) is False


def test_three_node_chain_returns_false():
    nodes = make_chain(3)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("length", list(range(1, 21)))
def test_acyclic_chains_of_many_lengths_return_false(length):
    nodes = make_chain(length)
    assert detect_cycle(nodes[0]) is False


def test_acyclic_chain_started_from_middle_returns_false():
    nodes = make_chain(10)
    assert detect_cycle(nodes[5]) is False


def test_acyclic_chain_with_equal_values_returns_false():
    # Guards against implementations that compare values instead of identity.
    nodes = [Node(0) for _ in range(6)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    assert detect_cycle(nodes[0]) is False


def test_long_acyclic_list_returns_false():
    nodes = make_chain(10001)
    assert detect_cycle(nodes[0]) is False


def test_separate_cyclic_list_does_not_affect_acyclic_head():
    # Two independent lists: the first is acyclic, the second is cyclic.
    acyclic = make_chain(4)
    cyclic = make_tail_and_cycle(0, 3)
    assert detect_cycle(acyclic[0]) is False
    assert detect_cycle(cyclic[0]) is True


# ---------------------------------------------------------------------------
# Cyclic lists: minimal and small cases
# ---------------------------------------------------------------------------

def test_self_loop_head_returns_true():
    head = Node("a")
    head.successor = head
    assert detect_cycle(head) is True


def test_two_node_cycle_returns_true():
    nodes = make_tail_and_cycle(0, 2)
    assert detect_cycle(nodes[0]) is True


def test_three_node_cycle_returns_true():
    nodes = make_tail_and_cycle(0, 3)
    assert detect_cycle(nodes[0]) is True


def test_self_loop_after_tail_returns_true():
    nodes = make_chain(3)
    nodes[2].successor = nodes[2]
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize(
    "tail,cycle_len",
    [(t, c) for t in range(0, 6) for c in range(1, 6)],
    ids=lambda pair: str(pair),
)
def test_tail_then_cycle_returns_true(tail, cycle_len):
    nodes = make_tail_and_cycle(tail, cycle_len)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize(
    "size,back_index",
    [(n, idx) for n in range(1, 9) for idx in range(n)],
    ids=lambda pair: str(pair),
)
def test_back_edge_to_any_index_returns_true(size, back_index):
    nodes = make_chain(size)
    nodes[-1].successor = nodes[back_index]
    assert detect_cycle(nodes[0]) is True


def test_cycle_not_containing_head_returns_true():
    # head -> a -> b -> c -> b  (head is outside the cycle)
    head = Node("head")
    a = Node("a")
    b = Node("b")
    c = Node("c")
    head.successor = a
    a.successor = b
    b.successor = c
    c.successor = b
    assert detect_cycle(head) is True


def test_cycle_entered_from_middle_of_long_tail_returns_true():
    nodes = make_tail_and_cycle(50, 7)
    assert detect_cycle(nodes[0]) is True


def test_cycle_with_equal_values_returns_true():
    # Guards against implementations that compare values instead of identity.
    nodes = [Node(0) for _ in range(5)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    nodes[-1].successor = nodes[1]
    assert detect_cycle(nodes[0]) is True


# ---------------------------------------------------------------------------
# Large inputs
# ---------------------------------------------------------------------------

def test_long_cycle_back_to_head_returns_true():
    nodes = make_tail_and_cycle(0, 10000)
    assert detect_cycle(nodes[0]) is True


def test_long_tail_with_cycle_returns_true():
    nodes = make_tail_and_cycle(5000, 1000)
    assert detect_cycle(nodes[0]) is True


def test_long_tail_with_self_loop_at_end_returns_true():
    nodes = make_chain(5000)
    nodes[-1].successor = nodes[-1]
    assert detect_cycle(nodes[0]) is True


# ---------------------------------------------------------------------------
# Behavioral properties
# ---------------------------------------------------------------------------

def test_repeated_calls_give_same_result():
    nodes = make_tail_and_cycle(3, 4)
    head = nodes[0]
    first = detect_cycle(head)
    second = detect_cycle(head)
    third = detect_cycle(head)
    assert first is True
    assert second is True
    assert third is True


def test_repeated_calls_on_acyclic_list_are_stable():
    nodes = make_chain(7)
    head = nodes[0]
    assert detect_cycle(head) is False
    assert detect_cycle(head) is False


def test_does_not_modify_successor_pointers_for_cyclic_list():
    nodes = make_tail_and_cycle(2, 3)
    before = [(n, n.successor) for n in nodes]
    detect_cycle(nodes[0])
    for node, expected_successor in before:
        assert node.successor is expected_successor


def test_does_not_modify_successor_pointers_for_acyclic_list():
    nodes = make_chain(6)
    before = [(n, n.successor) for n in nodes]
    detect_cycle(nodes[0])
    for node, expected_successor in before:
        assert node.successor is expected_successor


def test_does_not_modify_node_values():
    nodes = make_tail_and_cycle(2, 3)
    for index, node in enumerate(nodes):
        node.value = f"v{index}"
    detect_cycle(nodes[0])
    for index, node in enumerate(nodes):
        assert node.value == f"v{index}"
