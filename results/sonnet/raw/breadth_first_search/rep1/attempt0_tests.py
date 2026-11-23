import pytest

from breadth_first_search import breadth_first_search
from node import Node


def make(value, succ=None):
    return Node(value=value, successors=list(succ) if succ else [])


def link(a, *others):
    for o in others:
        a.successors.append(o)


def test_start_is_goal():
    a = make("a")
    assert breadth_first_search(a, a) is True


def test_start_is_goal_with_successors():
    b = make("b")
    a = make("a", [b])
    assert breadth_first_search(a, a) is True


def test_single_node_different_goal_unreachable():
    a = make("a")
    b = make("b")
    assert breadth_first_search(a, b) is False


def test_direct_successor():
    b = make("b")
    a = make("a", [b])
    assert breadth_first_search(a, b) is True


def test_direction_matters():
    b = make("b")
    a = make("a", [b])
    assert breadth_first_search(b, a) is False


def test_chain_reachable():
    nodes = [make(i) for i in range(6)]
    for i in range(5):
        link(nodes[i], nodes[i + 1])
    assert breadth_first_search(nodes[0], nodes[5]) is True
    assert breadth_first_search(nodes[2], nodes[4]) is True


def test_chain_reverse_unreachable():
    nodes = [make(i) for i in range(6)]
    for i in range(5):
        link(nodes[i], nodes[i + 1])
    assert breadth_first_search(nodes[5], nodes[0]) is False
    assert breadth_first_search(nodes[3], nodes[1]) is False


def test_disconnected_components():
    a = make("a")
    b = make("b", [a])
    c = make("c")
    d = make("d", [c])
    assert breadth_first_search(b, d) is False
    assert breadth_first_search(d, a) is False


def test_cycle_goal_unreachable_terminates():
    a = make("a")
    b = make("b", [a])
    link(a, b)
    z = make("z")
    assert breadth_first_search(a, z) is False


def test_cycle_goal_reachable():
    a = make("a")
    b = make("b")
    c = make("c")
    link(a, b)
    link(b, c)
    link(c, a)
    assert breadth_first_search(a, c) is True
    assert breadth_first_search(c, b) is True


def test_self_loop_unreachable_terminates():
    a = make("a")
    link(a, a)
    z = make("z")
    assert breadth_first_search(a, z) is False


def test_self_loop_with_other_successor():
    a = make("a")
    b = make("b")
    link(a, a, b)
    assert breadth_first_search(a, b) is True


def test_diamond():
    d = make("d")
    b = make("b", [d])
    c = make("c", [d])
    a = make("a", [b, c])
    assert breadth_first_search(a, d) is True
    assert breadth_first_search(b, c) is False


def test_goal_on_last_successor():
    kids = [make(i) for i in range(5)]
    a = make("a", kids)
    assert breadth_first_search(a, kids[-1]) is True
    assert breadth_first_search(a, kids[0]) is True


def test_goal_in_deeper_branch_of_second_child():
    g = make("g")
    x = make("x", [g])
    b = make("b")
    c = make("c", [x])
    a = make("a", [b, c])
    assert breadth_first_search(a, g) is True


def test_identity_not_equality():
    a = make("a", [make("same")])
    other = make("same")
    assert breadth_first_search(a, other) is False


def test_shared_node_visited_via_multiple_paths():
    g = make("g")
    shared = make("s", [g])
    b = make("b", [shared])
    c = make("c", [shared])
    a = make("a", [b, c])
    assert breadth_first_search(a, g) is True


def test_long_chain():
    nodes = [make(i) for i in range(500)]
    for i in range(499):
        link(nodes[i], nodes[i + 1])
    assert breadth_first_search(nodes[0], nodes[499]) is True
    assert breadth_first_search(nodes[499], nodes[0]) is False


def test_cycle_with_exit_to_goal():
    a = make("a")
    b = make("b")
    c = make("c")
    g = make("g")
    link(a, b)
    link(b, a, c)
    link(c, g)
    assert breadth_first_search(a, g) is True


def test_goal_only_points_to_start_unreachable():
    a = make("a")
    g = make("g", [a])
    assert breadth_first_search(a, g) is False
