import pytest

from detect_cycle import detect_cycle
from node import Node


def make_chain(n, cycle_to=None):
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
    assert detect_cycle(make_chain(2)[0]) is False


def test_two_nodes_cycle_to_head():
    assert detect_cycle(make_chain(2, 0)[0]) is True


def test_two_nodes_self_loop_on_tail():
    assert detect_cycle(make_chain(2, 1)[0]) is True


@pytest.mark.parametrize("n", [3, 4, 5, 6, 7, 10, 11, 50, 101])
def test_acyclic_chains(n):
    assert detect_cycle(make_chain(n)[0]) is False


@pytest.mark.parametrize("n", [3, 4, 5, 6, 7, 10, 11, 50, 101])
def test_cycle_to_head(n):
    assert detect_cycle(make_chain(n, 0)[0]) is True


@pytest.mark.parametrize("n", [3, 4, 5, 6, 7, 10, 11, 50, 101])
def test_cycle_to_tail_self_loop(n):
    assert detect_cycle(make_chain(n, n - 1)[0]) is True


@pytest.mark.parametrize("n,k", [(5, 1), (5, 2), (5, 3), (6, 2), (7, 3),
                                 (8, 4), (10, 1), (10, 5), (20, 7), (31, 13)])
def test_cycle_in_middle(n, k):
    assert detect_cycle(make_chain(n, k)[0]) is True


def test_cycle_not_including_head_three_nodes():
    nodes = make_chain(3, 1)
    assert detect_cycle(nodes[0]) is True


def test_starting_inside_cycle():
    nodes = make_chain(6, 2)
    assert detect_cycle(nodes[3]) is True


def test_starting_after_tail_of_acyclic_part():
    nodes = make_chain(6)
    assert detect_cycle(nodes[5]) is False
    assert detect_cycle(nodes[4]) is False


def test_pure_ring():
    nodes = make_chain(4, 0)
    assert detect_cycle(nodes[2]) is True


def test_values_equal_do_not_imply_cycle():
    a, b, c = Node(1), Node(1), Node(1)
    a.successor = b
    b.successor = c
    assert detect_cycle(a) is False


def test_odd_length_acyclic_ends_with_hare_none():
    assert detect_cycle(make_chain(5)[0]) is False


def test_even_length_acyclic_ends_with_hare_successor_none():
    assert detect_cycle(make_chain(6)[0]) is False


def test_object_without_successor_raises():
    with pytest.raises(AttributeError):
        detect_cycle(object())
