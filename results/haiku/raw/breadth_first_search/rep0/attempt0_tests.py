import random

import pytest

from breadth_first_search import breadth_first_search
from node import Node


class G:
    """Minimal digraph node with an explicit, per-instance successors list."""

    def __init__(self, name, successors=None):
        self.name = name
        self.successors = [] if successors is None else list(successors)

    def __repr__(self):
        return f"G({self.name!r})"


class EqualsEverything:
    """Node whose __eq__ claims equality with every other object.

    An implementation that compares with == instead of `is` would
    wrongly report reachability here.
    """

    def __init__(self, name):
        self.name = name
        self.successors = []

    def __eq__(self, other):
        return True

    def __hash__(self):
        return id(self)


def link(src, *dsts):
    src.successors.extend(dsts)


def reference_reachable(start, goal):
    """Independent DFS reference used to cross-check results."""
    seen = set()
    stack = [start]
    while stack:
        n = stack.pop()
        if n is goal:
            return True
        if id(n) in seen:
            continue
        seen.add(id(n))
        stack.extend(n.successors)
    return False


# ---------- Trivial and direct cases ----------

def test_start_is_goal_returns_true():
    a = G("a")
    assert breadth_first_search(a, a) is True


def test_start_is_goal_even_with_successors():
    a = G("a")
    b = G("b")
    link(a, b)
    assert breadth_first_search(a, a) is True


def test_isolated_distinct_nodes_return_false():
    a = G("a")
    b = G("b")
    assert breadth_first_search(a, b) is False


def test_direct_successor_returns_true():
    a = G("a")
    b = G("b")
    link(a, b)
    assert breadth_first_search(a, b) is True


def test_no_successors_returns_false():
    a = G("a")
    b = G("b")
    assert breadth_first_search(a, b) is False


def test_returns_exact_bool_type():
    a = G("a")
    b = G("b")
    link(a, b)
    assert type(breadth_first_search(a, b)) is bool
    assert type(breadth_first_search(b, a)) is bool


# ---------- Chains (path length boundaries) ----------

@pytest.mark.parametrize("length", [1, 2, 3, 5, 10, 100])
def test_chain_goal_at_end_reachable(length):
    nodes = [G(i) for i in range(length + 1)]
    for left, right in zip(nodes, nodes[1:]):
        link(left, right)
    assert breadth_first_search(nodes[0], nodes[-1]) is True


@pytest.mark.parametrize("length", [1, 2, 3, 5, 10, 100])
def test_chain_goal_past_end_unreachable(length):
    nodes = [G(i) for i in range(length + 1)]
    for left, right in zip(nodes, nodes[1:]):
        link(left, right)
    extra = G("extra")
    assert breadth_first_search(nodes[0], extra) is False


def test_chain_goal_in_middle_reachable():
    nodes = [G(i) for i in range(6)]
    for left, right in zip(nodes, nodes[1:]):
        link(left, right)
    assert breadth_first_search(nodes[0], nodes[3]) is True


def test_long_chain_does_not_recurse_too_deep():
    nodes = [G(i) for i in range(5000)]
    for left, right in zip(nodes, nodes[1:]):
        link(left, right)
    assert breadth_first_search(nodes[0], nodes[-1]) is True


# ---------- Directedness ----------

def test_edges_are_directed_reverse_is_unreachable():
    a = G("a")
    b = G("b")
    link(a, b)
    assert breadth_first_search(a, b) is True
    assert breadth_first_search(b, a) is False


def test_goal_only_reachable_backwards_is_false():
    a, b, c = G("a"), G("b"), G("c")
    link(a, b)
    link(c, b)
    assert breadth_first_search(a, c) is False
    assert breadth_first_search(c, a) is False


# ---------- Cycles and termination ----------

def test_two_cycle_unreachable_goal_terminates_false():
    a, b = G("a"), G("b")
    link(a, b)
    link(b, a)
    c = G("c")
    assert breadth_first_search(a, c) is False


def test_cycle_goal_reachable_in_cycle():
    a, b, c = G("a"), G("b"), G("c")
    link(a, b)
    link(b, c)
    link(c, a)
    assert breadth_first_search(c, b) is True
    assert breadth_first_search(a, c) is True


def test_self_loop_start_unreachable_other_node():
    a = G("a")
    link(a, a)
    b = G("b")
    assert breadth_first_search(a, b) is False


def test_self_loop_start_goal_itself():
    a = G("a")
    link(a, a)
    assert breadth_first_search(a, a) is True


def test_large_cycle_terminates():
    nodes = [G(i) for i in range(200)]
    for i, n in enumerate(nodes):
        link(n, nodes[(i + 1) % len(nodes)])
    assert breadth_first_search(nodes[0], nodes[-1]) is True
    outsider = G("outsider")
    assert breadth_first_search(nodes[0], outsider) is False


# ---------- Branching and shared structure ----------

def test_diamond_goal_reachable_via_either_branch():
    s, left, right, t = G("s"), G("l"), G("r"), G("t")
    link(s, left, right)
    link(left, t)
    link(right, t)
    assert breadth_first_search(s, t) is True


def test_goal_behind_seen_shared_node_is_found():
    # Shared node 'm' is reachable from two branches; goal sits beyond it.
    s, x, y, m, goal = G("s"), G("x"), G("y"), G("m"), G("goal")
    link(s, x, y)
    link(x, m)
    link(y, m)
    link(m, goal)
    assert breadth_first_search(s, goal) is True


def test_duplicate_successor_entries_are_harmless():
    s, t = G("s"), G("t")
    link(s, t, t, t)
    assert breadth_first_search(s, t) is True
    u = G("u")
    link(s, u, u)
    assert breadth_first_search(s, u) is True


def test_wide_fan_out_goal_last_child():
    s = G("s")
    children = [G(i) for i in range(500)]
    link(s, *children)
    assert breadth_first_search(s, children[-1]) is True


def test_wide_fan_out_goal_absent():
    s = G("s")
    children = [G(i) for i in range(500)]
    link(s, *children)
    assert breadth_first_search(s, G("missing")) is False


def test_goal_reachable_only_through_deeper_branch():
    s, a, b, c, goal = G("s"), G("a"), G("b"), G("c"), G("goal")
    link(s, a, b)
    link(a, c)
    link(c, goal)
    # b is a dead end
    assert breadth_first_search(s, goal) is True


# ---------- Identity semantics ----------

def test_equal_but_distinct_goal_is_not_matched():
    start = EqualsEverything("start")
    goal = EqualsEverything("goal")
    # start has no successors; the only way to get True would be via ==
    assert breadth_first_search(start, goal) is False


def test_equal_but_distinct_intermediate_does_not_claim_goal():
    start = EqualsEverything("start")
    middle = EqualsEverything("middle")
    goal = EqualsEverything("goal")
    link(start, middle)
    assert breadth_first_search(start, goal) is False


def test_identity_match_with_equality_objects_still_true():
    start = EqualsEverything("start")
    goal = EqualsEverything("goal")
    link(start, goal)
    assert breadth_first_search(start, goal) is True


# ---------- Edge cases with None and sentinels ----------

def test_none_start_and_none_goal_returns_true():
    assert breadth_first_search(None, None) is True


def test_none_goal_with_node_start_returns_false():
    a = G("a")
    assert breadth_first_search(a, None) is False


def test_start_without_successors_attribute_raises():
    class Bare:
        pass

    with pytest.raises(AttributeError):
        breadth_first_search(Bare(), G("goal"))


def test_successor_without_successors_attribute_raises_when_expanded():
    class Bare:
        pass

    a = G("a")
    a.successors.append(Bare())
    with pytest.raises(AttributeError):
        breadth_first_search(a, G("goal"))


# ---------- Non-mutation and determinism ----------

def test_does_not_mutate_graph_structure():
    a, b, c = G("a"), G("b"), G("c")
    link(a, b, c)
    link(b, a)
    before = {id(n): list(n.successors) for n in (a, b, c)}
    breadth_first_search(a, G("x"))
    breadth_first_search(c, a)
    after = {id(n): list(n.successors) for n in (a, b, c)}
    assert before == after


def test_repeated_calls_give_same_result():
    a, b = G("a"), G("b")
    link(a, b)
    results = [breadth_first_search(a, b) for _ in range(5)]
    assert results == [True] * 5
    results_neg = [breadth_first_search(b, a) for _ in range(5)]
    assert results_neg == [False] * 5


# ---------- Cross-check against reference on seeded random graphs ----------

@pytest.mark.parametrize("seed", [1, 42, 20240601])
def test_matches_reference_on_seeded_random_digraphs(seed):
    rng = random.Random(seed)
    nodes = [G(i) for i in range(25)]
    for src in nodes:
        for dst in nodes:
            if rng.random() < 0.08:
                link(src, dst)
    for start in nodes:
        for goal in nodes:
            expected = reference_reachable(start, goal)
            assert breadth_first_search(start, goal) is expected, (
                f"mismatch for start={start} goal={goal}"
            )


# ---------- Using the provided Node helper ----------

def test_node_helper_direct_successor():
    a = Node("a", successors=[])
    b = Node("b", successors=[])
    a.successors.append(b)
    assert breadth_first_search(a, b) is True
    assert breadth_first_search(b, a) is False


def test_node_helper_chain_with_explicit_lists():
    nodes = [Node(i, successors=[]) for i in range(4)]
    for left, right in zip(nodes, nodes[1:]):
        left.successors.append(right)
    assert breadth_first_search(nodes[0], nodes[3]) is True
    assert breadth_first_search(nodes[3], nodes[0]) is False


def test_node_helper_default_lists_not_shared_between_instances_for_search():
    # Each node is built with an explicit list, so searching one graph must
    # not leak reachability into another independent graph.
    a = Node("a", successors=[])
    b = Node("b", successors=[])
    c = Node("c", successors=[])
    a.successors.append(b)
    assert breadth_first_search(a, b) is True
    assert breadth_first_search(c, b) is False
