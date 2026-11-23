import pytest

from detect_cycle import detect_cycle
from node import Node


def build(n, cycle_to=None):
    """Build a chain of n nodes; the tail links to nodes[cycle_to] if given."""
    nodes = [Node(value=i) for i in range(n)]
    for i in range(n - 1):
        nodes[i].successor = nodes[i + 1]
    if cycle_to is not None and n > 0:
        nodes[-1].successor = nodes[cycle_to]
    return nodes


def test_none_is_not_cyclic():
    assert detect_cycle(None) is False


def test_single_node_no_cycle():
    assert detect_cycle(Node(1)) is False


def test_single_node_self_loop():
    n = Node(1)
    n.successor = n
    assert detect_cycle(n) is True


@pytest.mark.parametrize("n", list(range(2, 15)))
def test_acyclic_lengths(n):
    assert detect_cycle(build(n)[0]) is False


@pytest.mark.parametrize("n", list(range(1, 15)))
def test_cycle_to_head(n):
    assert detect_cycle(build(n, cycle_to=0)[0]) is True


@pytest.mark.parametrize("n", list(range(2, 15)))
def test_cycle_to_last_node_self_loop(n):
    assert detect_cycle(build(n, cycle_to=n - 1)[0]) is True


@pytest.mark.parametrize("n,start", [(n, s) for n in range(2, 12) for s in range(n)])
def test_cycle_at_every_position(n, start):
    assert detect_cycle(build(n, cycle_to=start)[0]) is True


def test_two_nodes_no_cycle():
    a, b = build(2)
    assert detect_cycle(a) is False


def test_two_node_cycle():
    a, b = build(2, cycle_to=0)
    assert detect_cycle(a) is True


def test_three_node_cycle_from_middle():
    nodes = build(3, cycle_to=1)
    assert detect_cycle(nodes[0]) is True


def test_long_acyclic():
    assert detect_cycle(build(1000)[0]) is False


def test_long_cyclic():
    assert detect_cycle(build(1000, cycle_to=500)[0]) is True


def test_long_cycle_to_head():
    assert detect_cycle(build(999, cycle_to=0)[0]) is True


def test_equal_values_not_confused_with_identity():
    a, b, c = Node(5), Node(5), Node(5)
    a.successor = b
    b.successor = c
    assert detect_cycle(a) is False


def test_equal_values_with_cycle():
    a, b, c = Node(5), Node(5), Node(5)
    a.successor = b
    b.successor = c
    c.successor = b
    assert detect_cycle(a) is True


def test_cycle_not_involving_head_detected_from_middle_node():
    nodes = build(5, cycle_to=2)
    assert detect_cycle(nodes[3]) is True
    assert detect_cycle(nodes[0]) is True


def test_starting_from_tail_of_acyclic():
    nodes = build(5)
    assert detect_cycle(nodes[-1]) is False
    assert detect_cycle(nodes[-2]) is False


def test_returns_bool():
    assert isinstance(detect_cycle(build(4)[0]), bool)
    assert isinstance(detect_cycle(build(4, cycle_to=1)[0]), bool)
