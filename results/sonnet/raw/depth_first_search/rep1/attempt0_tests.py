import pytest

from depth_first_search import depth_first_search
from node import Node


def make(name):
    return Node(value=name, successors=[])


def link(a, *others):
    for o in others:
        a.successors.append(o)


def test_start_is_goal():
    a = make("a")
    assert depth_first_search(a, a) is True


def test_start_is_goal_with_self_loop():
    a = make("a")
    link(a, a)
    assert depth_first_search(a, a) is True


def test_no_successors_different_goal():
    a, b = make("a"), make("b")
    assert depth_first_search(a, b) is False


def test_direct_successor():
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(a, b) is True


def test_direction_matters():
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(b, a) is False


def test_chain_reachable():
    nodes = [make(i) for i in range(6)]
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert depth_first_search(nodes[0], nodes[-1]) is True
    assert depth_first_search(nodes[2], nodes[4]) is True


def test_chain_reverse_unreachable():
    nodes = [make(i) for i in range(6)]
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert depth_first_search(nodes[-1], nodes[0]) is False
    assert depth_first_search(nodes[3], nodes[1]) is False


def test_goal_in_second_branch():
    a, b, c, d = make("a"), make("b"), make("c"), make("d")
    link(a, b, c)
    link(c, d)
    assert depth_first_search(a, d) is True


def test_goal_in_last_of_many_successors():
    a = make("a")
    others = [make(i) for i in range(5)]
    link(a, *others)
    assert depth_first_search(a, others[-1]) is True
    assert depth_first_search(a, others[0]) is True


def test_cycle_goal_unreachable_terminates():
    a, b, c, z = make("a"), make("b"), make("c"), make("z")
    link(a, b)
    link(b, c)
    link(c, a)
    assert depth_first_search(a, z) is False


def test_cycle_goal_reachable_through_cycle():
    a, b, c, d = make("a"), make("b"), make("c"), make("d")
    link(a, b)
    link(b, a, c)
    link(c, d)
    assert depth_first_search(a, d) is True


def test_diamond_reachable():
    a, b, c, d = make("a"), make("b"), make("c"), make("d")
    link(a, b, c)
    link(b, d)
    link(c, d)
    assert depth_first_search(a, d) is True


def test_diamond_unreachable_goal_visits_shared_node_twice():
    a, b, c, d, z = make("a"), make("b"), make("c"), make("d"), make("z")
    link(a, b, c)
    link(b, d)
    link(c, d)
    assert depth_first_search(a, z) is False


def test_shared_node_visited_first_then_goal_in_later_branch():
    a, b, c, d, g = make("a"), make("b"), make("c"), make("d"), make("g")
    link(a, b, c)
    link(b, d)
    link(c, d, g)
    assert depth_first_search(a, g) is True


def test_disconnected_goal():
    a, b, x, y = make("a"), make("b"), make("x"), make("y")
    link(a, b)
    link(x, y)
    assert depth_first_search(a, y) is False


def test_goal_compared_by_identity_not_value():
    a = make("a")
    b = make("same")
    twin = make("same")
    link(a, b)
    assert depth_first_search(a, twin) is False
    assert depth_first_search(a, b) is True


def test_goal_with_own_successors_found():
    a, b, c = make("a"), make("b"), make("c")
    link(a, b)
    link(b, c)
    assert depth_first_search(a, b) is True


def test_long_chain():
    nodes = [make(i) for i in range(200)]
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert depth_first_search(nodes[0], nodes[-1]) is True
    assert depth_first_search(nodes[-1], nodes[0]) is False


def test_returns_bool():
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(a, b) is True
    assert depth_first_search(b, a) is False


def test_repeated_calls_independent():
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(a, b) is True
    assert depth_first_search(a, b) is True


def test_none_start_raises():
    with pytest.raises(AttributeError):
        depth_first_search(None, make("a"))
