import pytest

from depth_first_search import depth_first_search
from node import Node


def mk(value=None):
    return Node(value=value, successors=[])


def link(a, *bs):
    for b in bs:
        a.successors.append(b)


def test_start_is_goal():
    a = mk("a")
    assert depth_first_search(a, a) is True


def test_start_is_goal_with_self_loop():
    a = mk("a")
    link(a, a)
    assert depth_first_search(a, a) is True


def test_direct_successor():
    a, b = mk("a"), mk("b")
    link(a, b)
    assert depth_first_search(a, b) is True


def test_direct_edge_wrong_direction():
    a, b = mk("a"), mk("b")
    link(a, b)
    assert depth_first_search(b, a) is False


def test_no_successors_different_goal():
    a, b = mk("a"), mk("b")
    assert depth_first_search(a, b) is False


def test_two_step_path():
    a, b, c = mk(), mk(), mk()
    link(a, b)
    link(b, c)
    assert depth_first_search(a, c) is True


def test_reverse_of_chain_unreachable():
    a, b, c = mk(), mk(), mk()
    link(a, b)
    link(b, c)
    assert depth_first_search(c, a) is False
    assert depth_first_search(c, b) is False
    assert depth_first_search(b, a) is False


def test_goal_in_second_branch():
    a, b, c, d = mk(), mk(), mk(), mk()
    link(a, b, c)
    link(b, d)  # d reachable via b; test c as goal instead
    assert depth_first_search(a, c) is True


def test_goal_in_last_branch_after_dead_ends():
    a, b, c, d, g = mk(), mk(), mk(), mk(), mk()
    link(a, b, c, d)
    link(d, g)
    assert depth_first_search(a, g) is True


def test_goal_in_first_branch_deep():
    a, b, c, g = mk(), mk(), mk(), mk()
    link(a, b, c)
    link(b, g)
    assert depth_first_search(a, g) is True


def test_simple_cycle_goal_unreachable_terminates():
    a, b, c, g = mk(), mk(), mk(), mk()
    link(a, b)
    link(b, c)
    link(c, a)
    assert depth_first_search(a, g) is False


def test_cycle_goal_reachable():
    a, b, c, g = mk(), mk(), mk(), mk()
    link(a, b)
    link(b, c)
    link(c, a, g)
    assert depth_first_search(a, g) is True


def test_self_loop_goal_unreachable():
    a, g = mk(), mk()
    link(a, a)
    assert depth_first_search(a, g) is False


def test_diamond_reachable():
    a, b, c, d = mk(), mk(), mk(), mk()
    link(a, b, c)
    link(b, d)
    link(c, d)
    assert depth_first_search(a, d) is True


def test_diamond_unreachable_goal():
    a, b, c, d, g = mk(), mk(), mk(), mk(), mk()
    link(a, b, c)
    link(b, d)
    link(c, d)
    assert depth_first_search(a, g) is False


def test_goal_reachable_through_shared_node_after_visit():
    # b visited first via a->b->d; then c->d already visited; goal via c->g
    a, b, c, d, g = mk(), mk(), mk(), mk(), mk()
    link(a, b, c)
    link(b, d)
    link(c, d, g)
    assert depth_first_search(a, g) is True


def test_goal_identity_not_value_equality():
    a, b = mk("same"), mk("same")
    link(a)
    assert depth_first_search(a, b) is False


def test_disconnected_component():
    a, b, c, d = mk(), mk(), mk(), mk()
    link(a, b)
    link(c, d)
    assert depth_first_search(a, d) is False
    assert depth_first_search(c, d) is True


def test_long_chain():
    nodes = [mk(i) for i in range(200)]
    for x, y in zip(nodes, nodes[1:]):
        link(x, y)
    assert depth_first_search(nodes[0], nodes[-1]) is True
    assert depth_first_search(nodes[-1], nodes[0]) is False


def test_goal_behind_start_in_cycle_from_middle():
    a, b, c = mk(), mk(), mk()
    link(a, b)
    link(b, c)
    link(c, a)
    assert depth_first_search(b, a) is True
    assert depth_first_search(c, b) is True


def test_returns_bool():
    a, b = mk(), mk()
    assert depth_first_search(a, b) is False
    link(a, b)
    assert depth_first_search(a, b) is True


def test_repeated_calls_independent():
    a, b = mk(), mk()
    link(a, b)
    assert depth_first_search(a, b) is True
    assert depth_first_search(a, b) is True
    assert depth_first_search(b, a) is False
