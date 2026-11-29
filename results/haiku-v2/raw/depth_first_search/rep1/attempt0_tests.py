import pytest

from depth_first_search import depth_first_search
from node import Node


def make(name):
    """Create a node with its own fresh successors list (avoids shared mutable defaults)."""
    return Node(name, successors=[])


def link(src, *dsts):
    """Add directed edges src -> each dst."""
    for dst in dsts:
        src.successors.append(dst)
    return src


# ---------------------------------------------------------------------------
# Basic reachability
# ---------------------------------------------------------------------------

def test_start_is_goal_returns_true():
    a = make("a")
    assert depth_first_search(a, a) is True


def test_single_isolated_node_different_goal_returns_false():
    a = make("a")
    b = make("b")
    assert depth_first_search(a, b) is False


def test_direct_successor_is_reachable():
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(a, b) is True


def test_direct_edge_is_directed_not_reversed():
    a, b = make("a"), make("b")
    link(b, a)  # only b -> a exists
    assert depth_first_search(a, b) is False


def test_returns_bool_type_for_true_and_false():
    a, b = make("a"), make("b")
    link(a, b)
    assert type(depth_first_search(a, b)) is bool
    assert type(depth_first_search(b, a)) is bool


@pytest.mark.parametrize("length", [1, 2, 3, 5, 10])
def test_chain_of_given_length_reaches_end(length):
    nodes = [make(f"n{i}") for i in range(length + 1)]
    for i in range(length):
        link(nodes[i], nodes[i + 1])
    assert depth_first_search(nodes[0], nodes[-1]) is True


@pytest.mark.parametrize("length", [1, 2, 3, 5, 10])
def test_chain_does_not_reach_predecessor(length):
    nodes = [make(f"n{i}") for i in range(length + 1)]
    for i in range(length):
        link(nodes[i], nodes[i + 1])
    assert depth_first_search(nodes[-1], nodes[0]) is False


def test_middle_of_chain_is_reachable_from_start():
    a, b, c, d = make("a"), make("b"), make("c"), make("d")
    link(a, b)
    link(b, c)
    link(c, d)
    assert depth_first_search(a, c) is True
    assert depth_first_search(b, d) is True


# ---------------------------------------------------------------------------
# Branching and diamonds
# ---------------------------------------------------------------------------

def test_goal_in_second_branch_is_found():
    s, x, y, g = make("s"), make("x"), make("y"), make("g")
    link(s, x, y)
    link(y, g)
    assert depth_first_search(s, g) is True


def test_goal_in_first_branch_is_found():
    s, x, y, g = make("s"), make("x"), make("y"), make("g")
    link(s, x, y)
    link(x, g)
    assert depth_first_search(s, g) is True


def test_all_branches_dead_end_returns_false():
    s, x, y, g = make("s"), make("x"), make("y"), make("g")
    link(s, x, y)
    assert depth_first_search(s, g) is False


def test_diamond_graph_reaches_sink():
    s, l, r, t = make("s"), make("l"), make("r"), make("t")
    link(s, l, r)
    link(l, t)
    link(r, t)
    assert depth_first_search(s, t) is True


def test_diamond_graph_reaches_middle_node():
    s, l, r, t = make("s"), make("l"), make("r"), make("t")
    link(s, l, r)
    link(l, t)
    link(r, t)
    assert depth_first_search(s, r) is True


def test_shared_node_reached_via_multiple_paths_still_correct():
    # Many paths converge on a shared node that leads to a dead end,
    # while the goal sits on a separate branch.
    s = make("s")
    hub = make("hub")
    goal = make("goal")
    a, b, c = make("a"), make("b"), make("c")
    link(s, a, b, c, goal)
    link(a, hub)
    link(b, hub)
    link(c, hub)
    assert depth_first_search(s, goal) is True
    assert depth_first_search(s, make("unrelated")) is False


def test_goal_only_reachable_through_shared_hub():
    s, a, b, hub, goal = (make(n) for n in ["s", "a", "b", "hub", "goal"])
    link(s, a, b)
    link(a, hub)
    link(b, hub)
    link(hub, goal)
    assert depth_first_search(s, goal) is True


# ---------------------------------------------------------------------------
# Cycles (termination and correctness)
# ---------------------------------------------------------------------------

def test_self_loop_start_not_goal_returns_false_and_terminates():
    a, b = make("a"), make("b")
    link(a, a)
    assert depth_first_search(a, b) is False


def test_self_loop_start_is_goal_returns_true():
    a = make("a")
    link(a, a)
    assert depth_first_search(a, a) is True


def test_two_node_cycle_without_goal_returns_false():
    a, b, g = make("a"), make("b"), make("g")
    link(a, b)
    link(b, a)
    assert depth_first_search(a, g) is False


def test_cycle_with_goal_reachable_returns_true():
    a, b, c, g = make("a"), make("b"), make("c"), make("g")
    link(a, b)
    link(b, c)
    link(c, a)  # cycle back to start
    link(c, g)
    assert depth_first_search(a, g) is True


def test_goal_reachable_only_by_going_around_cycle():
    a, b, c, g = make("a"), make("b"), make("c"), make("g")
    link(a, b)
    link(b, a, c)  # back edge plus forward edge
    link(c, g)
    assert depth_first_search(a, g) is True


def test_cycle_start_reaches_goal_from_back_edge_only():
    # goal is reachable from b; start a is in the cycle.
    a, b, g = make("a"), make("b"), make("g")
    link(a, b)
    link(b, a)
    link(b, g)
    assert depth_first_search(a, g) is True


def test_large_cycle_without_goal_terminates():
    n = 50
    nodes = [make(f"c{i}") for i in range(n)]
    for i in range(n):
        link(nodes[i], nodes[(i + 1) % n])
    outside = make("outside")
    assert depth_first_search(nodes[0], outside) is False


def test_large_cycle_with_goal_on_cycle_returns_true():
    n = 50
    nodes = [make(f"c{i}") for i in range(n)]
    for i in range(n):
        link(nodes[i], nodes[(i + 1) % n])
    assert depth_first_search(nodes[0], nodes[n // 2]) is True


# ---------------------------------------------------------------------------
# Dead ends and disconnected components
# ---------------------------------------------------------------------------

def test_start_with_no_successors_is_false_unless_goal():
    a, b = make("a"), make("b")
    assert depth_first_search(a, b) is False
    assert depth_first_search(a, a) is True


def test_disconnected_component_not_reachable():
    a, b, c, d = make("a"), make("b"), make("c"), make("d")
    link(a, b)
    link(c, d)
    assert depth_first_search(a, d) is False
    assert depth_first_search(c, b) is False


def test_reachable_path_past_dead_end_branch():
    s, dead, mid, g = make("s"), make("dead"), make("mid"), make("g")
    link(s, dead, mid)
    link(mid, g)
    assert depth_first_search(s, g) is True


def test_goal_beyond_visited_cycle_not_confused_by_visited_set():
    # Visiting a cycle first must not block finding goal afterwards.
    s, c1, c2, g = make("s"), make("c1"), make("c2"), make("g")
    link(s, c1, g)
    link(c1, c2)
    link(c2, c1)
    assert depth_first_search(s, g) is True


# ---------------------------------------------------------------------------
# Identity semantics (goal compared by identity, not value)
# ---------------------------------------------------------------------------

def test_equal_valued_but_distinct_goal_is_not_found():
    a = make("same")
    b = make("b")
    link(a, b)
    impostor = make("same")
    assert depth_first_search(a, impostor) is False


def test_equal_valued_distinct_start_and_goal_is_false():
    x = make("v")
    y = make("v")
    assert depth_first_search(x, y) is False


def test_goal_identity_checked_on_reached_node():
    a, b = make("a"), make("b")
    link(a, b)
    same_value_other = make("b")
    assert depth_first_search(a, b) is True
    assert depth_first_search(a, same_value_other) is False


# ---------------------------------------------------------------------------
# Repeatability, state isolation, and non-mutation
# ---------------------------------------------------------------------------

def test_repeated_calls_give_same_result():
    a, b, c = make("a"), make("b"), make("c")
    link(a, b)
    link(b, a)
    first = depth_first_search(a, b)
    second = depth_first_search(a, b)
    third = depth_first_search(a, c)
    assert first is True
    assert second is True
    assert third is False


def test_visited_state_does_not_leak_between_calls():
    # If visited state persisted, the second call would wrongly return False.
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(a, b) is True
    assert depth_first_search(a, b) is True


def test_search_does_not_mutate_successor_lists():
    a, b, c = make("a"), make("b"), make("c")
    link(a, b, c)
    link(b, a)
    before_a = list(a.successors)
    before_b = list(b.successors)
    before_c = list(c.successors)
    depth_first_search(a, make("missing"))
    assert a.successors == before_a
    assert b.successors == before_b
    assert c.successors == before_c


def test_search_does_not_mutate_node_identity_or_values():
    a, b = make("a"), make("b")
    link(a, b)
    depth_first_search(a, b)
    assert a.value == "a"
    assert b.value == "b"
    assert a.successors == [b]


# ---------------------------------------------------------------------------
# Scale and boundary values
# ---------------------------------------------------------------------------

def test_wide_fanout_goal_is_last_successor():
    s = make("s")
    goal = make("goal")
    leaves = [make(f"leaf{i}") for i in range(1000)]
    link(s, *leaves, goal)
    assert depth_first_search(s, goal) is True


def test_wide_fanout_no_goal_returns_false():
    s = make("s")
    leaves = [make(f"leaf{i}") for i in range(1000)]
    link(s, *leaves)
    assert depth_first_search(s, make("missing")) is False


def test_deep_chain_reaches_far_end():
    depth = 200
    nodes = [make(f"n{i}") for i in range(depth + 1)]
    for i in range(depth):
        link(nodes[i], nodes[i + 1])
    assert depth_first_search(nodes[0], nodes[-1]) is True


def test_deep_chain_with_unreachable_goal_returns_false():
    depth = 200
    nodes = [make(f"n{i}") for i in range(depth + 1)]
    for i in range(depth):
        link(nodes[i], nodes[i + 1])
    assert depth_first_search(nodes[0], make("missing")) is False


def test_goal_is_immediate_successor_of_start_among_many():
    s = make("s")
    others = [make(f"o{i}") for i in range(50)]
    goal = make("goal")
    link(s, *others, goal)
    assert depth_first_search(s, goal) is True


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_start_and_none_goal_returns_true():
    # Identity check happens before attribute access, so None is found.
    assert depth_first_search(None, None) is True


def test_none_goal_with_real_start_returns_false():
    a, b = make("a"), make("b")
    link(a, b)
    assert depth_first_search(a, None) is False


def test_none_start_with_real_goal_raises_attribute_error():
    b = make("b")
    with pytest.raises(AttributeError):
        depth_first_search(None, b)


def test_successor_without_successors_attribute_raises():
    a = make("a")
    broken = object()  # has no `successors` attribute
    a.successors.append(broken)
    goal = make("goal")
    with pytest.raises(AttributeError):
        depth_first_search(a, goal)


def test_successors_not_iterable_raises_type_error():
    a = make("a")
    a.successors = None
    goal = make("goal")
    with pytest.raises(TypeError):
        depth_first_search(a, goal)
