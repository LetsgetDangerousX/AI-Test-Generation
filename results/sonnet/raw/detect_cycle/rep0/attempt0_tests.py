import pytest

from detect_cycle import detect_cycle
from node import Node


def build(n, cycle_to=None):
    nodes = [Node(i) for i in range(n)]
    for i in range(n - 1):
        nodes[i].successor = nodes[i + 1]
    if cycle_to is not None and n > 0:
        nodes[-1].successor = nodes[cycle_to]
    return nodes


def test_none_head():
    assert detect_cycle(None) is False


def test_single_node_no_cycle():
    assert detect_cycle(Node(1)) is False


def test_single_node_self_loop():
    n = Node(1)
    n.successor = n
    assert detect_cycle(n) is True


def test_two_nodes_no_cycle():
    assert detect_cycle(build(2)[0]) is False


def test_two_nodes_cycle_to_head():
    assert detect_cycle(build(2, 0)[0]) is True


def test_two_nodes_self_loop_at_tail():
    assert detect_cycle(build(2, 1)[0]) is True


def test_three_nodes_no_cycle():
    assert detect_cycle(build(3)[0]) is False


def test_three_nodes_cycle_to_head():
    assert detect_cycle(build(3, 0)[0]) is True


@pytest.mark.parametrize("n", list(range(1, 15)))
def test_acyclic_lists(n):
    assert detect_cycle(build(n)[0]) is False


@pytest.mark.parametrize("n", list(range(1, 12)))
def test_cycle_to_head(n):
    assert detect_cycle(build(n, 0)[0]) is True


@pytest.mark.parametrize("n", list(range(2, 12)))
def test_cycle_to_last_node_self_loop(n):
    assert detect_cycle(build(n, n - 1)[0]) is True


@pytest.mark.parametrize(
    "n,start",
    [(n, s) for n in range(2, 10) for s in range(0, n)],
)
def test_cycle_at_every_position(n, start):
    assert detect_cycle(build(n, start)[0]) is True


def test_long_acyclic():
    assert detect_cycle(build(1000)[0]) is False


def test_long_cyclic_middle():
    assert detect_cycle(build(1000, 500)[0]) is True


def test_long_cyclic_head():
    assert detect_cycle(build(1001, 0)[0]) is True


def test_even_and_odd_lengths_with_tail_cycle():
    assert detect_cycle(build(10, 3)[0]) is True
    assert detect_cycle(build(11, 3)[0]) is True


def test_duplicate_values_not_confused_with_identity():
    a, b, c = Node(1), Node(1), Node(1)
    a.successor = b
    b.successor = c
    assert detect_cycle(a) is False
    c.successor = b
    assert detect_cycle(a) is True


def test_cycle_not_involving_head_from_middle_node():
    nodes = build(6, 2)
    assert detect_cycle(nodes[3]) is True
    nodes2 = build(6)
    assert detect_cycle(nodes2[3]) is False


def test_returns_bool_type():
    assert isinstance(detect_cycle(build(4)[0]), bool)
    assert isinstance(detect_cycle(build(4, 1)[0]), bool)
