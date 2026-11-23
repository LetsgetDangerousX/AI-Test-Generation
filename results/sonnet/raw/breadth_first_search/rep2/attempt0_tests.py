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


def test_single_node_different_goal():
    a, b = make(2)
    assert breadth_first_search(a, b) is False


def test_direct_successor():
    a, b = make(2)
    link(a, b)
    assert breadth_first_search(a, b) is True


def test_directed_edge_not_reversible():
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


def test_chain_middle_to_end():
    nodes = make(5)
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert breadth_first_search(nodes[2], nodes[4]) is True
    assert breadth_first_search(nodes[2], nodes[1]) is False


def test_disconnected_components():
    a, b, c, d = make(4)
    link(a, b)
    link(c, d)
    assert breadth_first_search(a, d) is False
    assert breadth_first_search(c, b) is False


def test_cycle_goal_unreachable_terminates():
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


def test_self_loop_unreachable():
    a, b = make(2)
    link(a, a)
    assert breadth_first_search(a, b) is False


def test_self_loop_with_exit():
    a, b = make(2)
    link(a, a)
    link(a, b)
    assert breadth_first_search(a, b) is True


def test_diamond():
    a, b, c, d = make(4)
    link(a, b)
    link(a, c)
    link(b, d)
    link(c, d)
    assert breadth_first_search(a, d) is True


def test_goal_in_last_branch():
    root, x, y, z, goal = make(5)
    link(root, x)
    link(root, y)
    link(root, z)
    link(z, goal)
    assert breadth_first_search(root, goal) is True


def test_goal_deep_in_first_branch():
    root, x, y, x1, x2, goal = make(6)
    link(root, x)
    link(root, y)
    link(x, x1)
    link(x1, x2)
    link(x2, goal)
    assert breadth_first_search(root, goal) is True


def test_goal_is_second_successor():
    a, b, c = make(3)
    link(a, b)
    link(a, c)
    assert breadth_first_search(a, c) is True


def test_identity_not_equality():
    a = Node(value=1, successors=[])
    b = Node(value=1, successors=[])
    link(a, b)
    twin = Node(value=1, successors=[])
    assert breadth_first_search(a, twin) is False
    assert breadth_first_search(a, b) is True


def test_goal_not_in_graph():
    nodes = make(4)
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    outsider = Node(value=99, successors=[])
    assert breadth_first_search(nodes[0], outsider) is False


def test_duplicate_edges():
    a, b, c = make(3)
    link(a, b)
    link(a, b)
    link(b, c)
    link(b, c)
    assert breadth_first_search(a, c) is True


def test_duplicate_edges_unreachable():
    a, b, c = make(3)
    link(a, b)
    link(a, b)
    assert breadth_first_search(a, c) is False


def test_long_chain():
    nodes = make(500)
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert breadth_first_search(nodes[0], nodes[-1]) is True
    assert breadth_first_search(nodes[-1], nodes[0]) is False


def test_wide_graph_unreachable_goal():
    root = make(1)[0]
    kids = make(50)
    for k in kids:
        link(root, k)
    goal = Node(value="g", successors=[])
    assert breadth_first_search(root, goal) is False


def test_shared_node_visited_through_cycle_then_goal():
    a, b, c, d = make(4)
    link(a, b)
    link(b, a)
    link(b, c)
    link(c, b)
    link(c, d)
    assert breadth_first_search(a, d) is True


def test_goal_reachable_only_via_later_node_after_seen_node():
    a, b, c, goal = make(4)
    link(a, b)
    link(a, c)
    link(b, c)
    link(c, goal)
    assert breadth_first_search(a, goal) is True
