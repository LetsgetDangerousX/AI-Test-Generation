import pytest

from breadth_first_search import breadth_first_search
from node import Node


def make(n):
    return [Node(value=i, successors=[]) for i in range(n)]


def link(a, b):
    a.successors.append(b)


def test_start_is_goal():
    a = make(1)[0]
    assert breadth_first_search(a, a) is True


def test_start_is_goal_with_self_loop():
    a = make(1)[0]
    link(a, a)
    assert breadth_first_search(a, a) is True


def test_single_node_unreachable_other():
    a, b = make(2)
    assert breadth_first_search(a, b) is False


def test_direct_edge():
    a, b = make(2)
    link(a, b)
    assert breadth_first_search(a, b) is True


def test_edge_direction_matters():
    a, b = make(2)
    link(a, b)
    assert breadth_first_search(b, a) is False


def test_chain_reachable():
    nodes = make(6)
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert breadth_first_search(nodes[0], nodes[-1]) is True


def test_chain_reverse_unreachable():
    nodes = make(6)
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert breadth_first_search(nodes[-1], nodes[0]) is False


def test_chain_middle_start():
    nodes = make(5)
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert breadth_first_search(nodes[2], nodes[4]) is True
    assert breadth_first_search(nodes[2], nodes[1]) is False


def test_cycle_goal_not_reachable_terminates():
    a, b, c, d = make(4)
    link(a, b)
    link(b, c)
    link(c, a)
    assert breadth_first_search(a, d) is False


def test_cycle_goal_reachable():
    a, b, c = make(3)
    link(a, b)
    link(b, c)
    link(c, a)
    assert breadth_first_search(a, c) is True
    assert breadth_first_search(c, b) is True


def test_diamond():
    a, b, c, d = make(4)
    link(a, b)
    link(a, c)
    link(b, d)
    link(c, d)
    assert breadth_first_search(a, d) is True


def test_diamond_unreachable_sibling():
    a, b, c, d = make(4)
    link(a, b)
    link(a, c)
    link(b, d)
    assert breadth_first_search(b, c) is False
    assert breadth_first_search(c, d) is False


def test_goal_in_later_branch():
    a, b, c, d, e = make(5)
    link(a, b)
    link(a, c)
    link(b, d)
    link(c, e)
    assert breadth_first_search(a, e) is True


def test_goal_is_last_successor():
    nodes = make(5)
    for n in nodes[1:]:
        link(nodes[0], n)
    assert breadth_first_search(nodes[0], nodes[4]) is True


def test_equal_value_but_different_node_is_not_goal():
    a = Node(value=1, successors=[])
    b = Node(value=1, successors=[])
    assert breadth_first_search(a, b) is False


def test_disconnected_component():
    a, b, c, d = make(4)
    link(a, b)
    link(c, d)
    assert breadth_first_search(a, d) is False
    assert breadth_first_search(c, d) is True


def test_shared_successor_visited_once_and_found():
    a, b, c, d = make(4)
    link(a, b)
    link(a, c)
    link(b, c)
    link(c, d)
    assert breadth_first_search(a, d) is True


def test_long_chain():
    nodes = make(500)
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert breadth_first_search(nodes[0], nodes[-1]) is True
    assert breadth_first_search(nodes[-1], nodes[0]) is False


def test_dense_graph_terminates():
    nodes = make(30)
    for x in nodes[:-1]:
        for y in nodes[:-1]:
            link(x, y)
    assert breadth_first_search(nodes[0], nodes[-1]) is False
    assert breadth_first_search(nodes[0], nodes[-2]) is True


def test_goal_behind_cycle():
    a, b, c, d = make(4)
    link(a, b)
    link(b, a)
    link(b, c)
    link(c, b)
    link(c, d)
    assert breadth_first_search(a, d) is True
