import pytest

from depth_first_search import depth_first_search
from node import Node


def make(name):
    # Always pass a fresh successors list to avoid the shared mutable default.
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


def test_single_node_different_goal():
    a, b = make("a"), make("b")
    assert depth_first_search(a, b) is False


def test_direct_successor():
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(a, b) is True


def test_reverse_direction_not_reachable():
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(b, a) is False


def test_chain_reachable():
    nodes = [make(i) for i in range(6)]
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert depth_first_search(nodes[0], nodes[-1]) is True
    assert depth_first_search(nodes[2], nodes[4]) is True
    assert depth_first_search(nodes[4], nodes[2]) is False


def test_second_branch_contains_goal():
    a, b, c, g = make("a"), make("b"), make("c"), make("g")
    link(a, b, c)
    link(c, g)
    assert depth_first_search(a, g) is True


def test_last_successor_is_goal():
    a, b, c, d, g = (make(x) for x in "abcdg")
    link(a, b, c, d, g)
    assert depth_first_search(a, g) is True


def test_diamond():
    a, b, c, d = make("a"), make("b"), make("c"), make("d")
    link(a, b, c)
    link(b, d)
    link(c, d)
    assert depth_first_search(a, d) is True


def test_diamond_unreachable_goal():
    a, b, c, d, z = (make(x) for x in "abcdz")
    link(a, b, c)
    link(b, d)
    link(c, d)
    assert depth_first_search(a, z) is False


def test_cycle_goal_unreachable_terminates():
    a, b, c, z = make("a"), make("b"), make("c"), make("z")
    link(a, b)
    link(b, c)
    link(c, a)
    assert depth_first_search(a, z) is False


def test_cycle_goal_reachable():
    a, b, c, g = make("a"), make("b"), make("c"), make("g")
    link(a, b)
    link(b, c)
    link(c, a, g)
    assert depth_first_search(a, g) is True


def test_goal_reachable_after_visited_node_revisited():
    # a -> b -> a (cycle), a -> c -> g
    a, b, c, g = make("a"), make("b"), make("c"), make("g")
    link(a, b, c)
    link(b, a)
    link(c, g)
    assert depth_first_search(a, g) is True


def test_shared_node_visited_twice_then_goal():
    # a -> b -> x ; a -> c -> x -> g ; x already visited via b
    a, b, c, x, g = (make(n) for n in ["a", "b", "c", "x", "g"])
    link(a, b, c)
    link(b, x)
    link(c, x)
    link(x, g)
    assert depth_first_search(a, g) is True


def test_goal_not_in_graph():
    a, b = make("a"), make("b")
    link(a, b)
    outsider = make("outsider")
    assert depth_first_search(a, outsider) is False


def test_identity_not_equality():
    a = make("same")
    twin = make("same")
    link(a, twin)
    other = make("same")
    assert depth_first_search(a, other) is False
    assert depth_first_search(a, twin) is True


def test_disconnected_component():
    a, b, c, d = make("a"), make("b"), make("c"), make("d")
    link(a, b)
    link(c, d)
    assert depth_first_search(a, d) is False
    assert depth_first_search(c, d) is True


def test_deep_chain():
    n = 300
    nodes = [make(i) for i in range(n)]
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert depth_first_search(nodes[0], nodes[-1]) is True


def test_returns_bool_type():
    a, b = make("a"), make("b")
    link(a, b)
    assert isinstance(depth_first_search(a, b), bool)
    assert isinstance(depth_first_search(b, a), bool)


def test_repeated_calls_independent():
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(a, b) is True
    assert depth_first_search(a, b) is True
    assert depth_first_search(b, a) is False
