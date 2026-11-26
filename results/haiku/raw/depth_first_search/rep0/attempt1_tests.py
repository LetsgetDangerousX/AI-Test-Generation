import pytest

from depth_first_search import depth_first_search
from node import Node


def make(value):
    """Create a node with its own fresh successors list."""
    return Node(value, successors=[])


def link(src, dst):
    """Add a directed edge src -> dst."""
    src.successors.append(dst)


def successor_snapshot(nodes):
    return [(n, list(n.successors)) for n in nodes]


# ---------------------------------------------------------------------------
# Basic cases
# ---------------------------------------------------------------------------

def test_start_is_goal_returns_true():
    a = make("a")
    assert depth_first_search(a, a) is True


def test_isolated_start_and_goal_returns_false():
    a = make("a")
    g = make("g")
    assert depth_first_search(a, g) is False


def test_direct_edge_returns_true():
    a = make("a")
    g = make("g")
    link(a, g)
    assert depth_first_search(a, g) is True


def test_reverse_edge_only_returns_false():
    # Search follows successors only; goal -> start does not help.
    a = make("a")
    g = make("g")
    link(g, a)
    assert depth_first_search(a, g) is False


def test_start_with_no_successors_and_distinct_goal_returns_false():
    a = make("a")
    b = make("b")
    assert depth_first_search(a, b) is False


def test_two_hop_path_returns_true():
    a, b, g = make("a"), make("b"), make("g")
    link(a, b)
    link(b, g)
    assert depth_first_search(a, g) is True


def test_goal_is_predecessor_of_reachable_node_returns_false():
    # a -> b and g -> b: g is not reachable from a.
    a, b, g = make("a"), make("b"), make("g")
    link(a, b)
    link(g, b)
    assert depth_first_search(a, g) is False


@pytest.mark.parametrize("length", [1, 2, 3, 5, 50, 300])
def test_chain_of_length_reaches_end(length):
    nodes = [make(i) for i in range(length)]
    for i in range(length - 1):
        link(nodes[i], nodes[i + 1])
    assert depth_first_search(nodes[0], nodes[-1]) is True


@pytest.mark.parametrize("length", [2, 3, 5, 50, 300])
def test_chain_with_unreachable_goal_returns_false(length):
    nodes = [make(i) for i in range(length)]
    for i in range(length - 1):
        link(nodes[i], nodes[i + 1])
    goal = make("unreachable")
    assert depth_first_search(nodes[0], goal) is False


def test_chain_searched_backwards_returns_false():
    nodes = [make(i) for i in range(10)]
    for i in range(9):
        link(nodes[i], nodes[i + 1])
    assert depth_first_search(nodes[9], nodes[0]) is False


# ---------------------------------------------------------------------------
# Branching
# ---------------------------------------------------------------------------

def test_goal_found_via_second_branch_after_dead_end():
    # First successor is a dead end; goal sits behind the second successor.
    a, dead, mid, g = make("a"), make("dead"), make("mid"), make("g")
    link(a, dead)
    link(a, mid)
    link(mid, g)
    assert depth_first_search(a, g) is True


def test_goal_found_via_last_of_many_branches():
    a = make("a")
    branches = [make(f"x{i}") for i in range(8)]
    g = make("g")
    for b in branches:
        link(a, b)
    link(branches[-1], g)
    assert depth_first_search(a, g) is True


def test_all_branches_dead_returns_false():
    a = make("a")
    branches = [make(f"x{i}") for i in range(5)]
    g = make("g")
    for b in branches:
        link(a, b)
    assert depth_first_search(a, g) is False


def test_goal_reached_through_deep_branch_not_first_branch():
    a = make("a")
    long_dead = [make(f"d{i}") for i in range(20)]
    for i in range(19):
        link(long_dead[i], long_dead[i + 1])
    g = make("g")
    link(a, long_dead[0])
    link(a, g)
    assert depth_first_search(a, g) is True


def test_diamond_graph_returns_true():
    a, b, c, d = make("a"), make("b"), make("c"), make("d")
    link(a, b)
    link(a, c)
    link(b, d)
    link(c, d)
    assert depth_first_search(a, d) is True


def test_shared_node_revisited_from_two_paths():
    # b is reachable via a->b and a->c->b; goal is after b.
    a, b, c, g = make("a"), make("b"), make("c"), make("g")
    link(a, b)
    link(a, c)
    link(c, b)
    link(b, g)
    assert depth_first_search(a, g) is True


# ---------------------------------------------------------------------------
# Cycles and self-loops
# ---------------------------------------------------------------------------

def test_self_loop_on_start_goal_unreachable_returns_false():
    a, g = make("a"), make("g")
    link(a, a)
    assert depth_first_search(a, g) is False


def test_self_loop_on_start_is_goal_returns_true():
    a = make("a")
    link(a, a)
    assert depth_first_search(a, a) is True


def test_three_cycle_with_unreachable_goal_terminates_false():
    a, b, c, g = make("a"), make("b"), make("c"), make("g")
    link(a, b)
    link(b, c)
    link(c, a)
    assert depth_first_search(a, g) is False


def test_three_cycle_reaches_goal_inside_cycle():
    a, b, c = make("a"), make("b"), make("c")
    link(a, b)
    link(b, c)
    link(c, a)
    assert depth_first_search(a, c) is True


def test_cycle_leading_out_to_goal_returns_true():
    a, b, g = make("a"), make("b"), make("g")
    link(a, b)
    link(b, a)
    link(b, g)
    assert depth_first_search(a, g) is True


def test_back_edge_to_start_from_deep_node_terminates():
    nodes = [make(i) for i in range(50)]
    for i in range(49):
        link(nodes[i], nodes[i + 1])
    link(nodes[49], nodes[0])
    goal = make("g")
    assert depth_first_search(nodes[0], goal) is False


# ---------------------------------------------------------------------------
# Identity semantics and value handling
# ---------------------------------------------------------------------------

class EqualByValue:
    """Nodes that compare equal by value but are distinct objects."""

    def __init__(self, value):
        self.value = value
        self.successors = []

    def __eq__(self, other):
        return isinstance(other, EqualByValue) and other.value == self.value

    def __hash__(self):
        return hash(self.value)


def test_goal_equal_by_value_but_distinct_object_is_not_matched():
    # The goal is matched by identity (`is`), not equality.
    start = EqualByValue("x")
    goal_copy = EqualByValue("x")
    start.successors.append(EqualByValue("y"))
    assert depth_first_search(start, goal_copy) is False


def test_value_equal_twin_of_start_is_treated_as_visited():
    # The visited set uses hash/equality, so a distinct node that compares
    # equal to an already-visited node is skipped as if it were visited.
    start = EqualByValue("x")
    twin = EqualByValue("x")
    goal = EqualByValue("g")
    start.successors.append(twin)
    twin.successors.append(goal)
    assert depth_first_search(start, goal) is False


def test_goal_identity_match_with_distinct_values_present():
    # Intermediate nodes with unrelated values do not block the identity match.
    start = EqualByValue("x")
    mid = EqualByValue("m")
    goal = EqualByValue("g")
    start.successors.append(mid)
    mid.successors.append(goal)
    assert depth_first_search(start, goal) is True


def test_value_equal_goal_copy_reachable_but_object_goal_not_matched():
    # A value-equal copy of the goal sits on the path; the real goal object
    # is unreachable, so the result is False.
    start = EqualByValue("x")
    goal = EqualByValue("g")
    copy_of_goal = EqualByValue("g")
    start.successors.append(copy_of_goal)
    assert depth_first_search(start, goal) is False


def test_nodes_with_same_value_are_distinct_graph_vertices():
    # Two nodes sharing value "dup" must not be confused with each other.
    a = make("dup")
    b = make("dup")
    g = make("g")
    link(a, b)
    link(b, g)
    assert depth_first_search(a, g) is True


# ---------------------------------------------------------------------------
# Larger / performance-sensitive graphs
# ---------------------------------------------------------------------------

def test_dense_layered_dag_unreachable_goal_completes_quickly():
    # Without a visited set this explores 2**39 paths.
    layers = [[make(f"L{i}_{j}") for j in range(2)] for i in range(40)]
    for i in range(39):
        for src in layers[i]:
            for dst in layers[i + 1]:
                link(src, dst)
    goal = make("isolated")
    assert depth_first_search(layers[0][0], goal) is False


def test_dense_layered_dag_reachable_goal_returns_true():
    layers = [[make(f"L{i}_{j}") for j in range(2)] for i in range(40)]
    for i in range(39):
        for src in layers[i]:
            for dst in layers[i + 1]:
                link(src, dst)
    assert depth_first_search(layers[0][0], layers[-1][1]) is True


def test_complete_graph_unreachable_goal_returns_false():
    nodes = [make(i) for i in range(25)]
    for src in nodes:
        for dst in nodes:
            if src is not dst:
                link(src, dst)
    goal = make("g")
    assert depth_first_search(nodes[0], goal) is False


# ---------------------------------------------------------------------------
# Side effects and repeatability
# ---------------------------------------------------------------------------

def test_does_not_mutate_graph_structure():
    a, b, c, g = make("a"), make("b"), make("c"), make("g")
    link(a, b)
    link(b, c)
    link(c, a)
    link(a, g)
    nodes = [a, b, c, g]
    before = successor_snapshot(nodes)
    depth_first_search(a, g)
    assert successor_snapshot(nodes) == before


def test_repeated_calls_give_same_result():
    a, b, g = make("a"), make("b"), make("g")
    link(a, b)
    link(b, a)
    link(b, g)
    first = depth_first_search(a, g)
    second = depth_first_search(a, g)
    assert first is True
    assert second is True


def test_repeated_calls_unreachable_stay_false():
    a, b, g = make("a"), make("b"), make("g")
    link(a, b)
    link(b, a)
    assert depth_first_search(a, g) is False
    assert depth_first_search(a, g) is False


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_start_without_successors_attribute_raises_attribute_error():
    class Bare:
        pass

    goal = make("g")
    with pytest.raises(AttributeError):
        depth_first_search(Bare(), goal)


def test_successor_without_successors_attribute_raises_attribute_error():
    class Bare:
        pass

    a = make("a")
    a.successors.append(Bare())
    goal = make("g")
    with pytest.raises(AttributeError):
        depth_first_search(a, goal)
