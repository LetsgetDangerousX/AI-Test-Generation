import random

import pytest

from breadth_first_search import breadth_first_search


class Node:
    """Minimal digraph node. Successor lists are always fresh per instance."""

    def __init__(self, name=None, successors=()):
        self.name = name
        self.successors = list(successors)

    def __repr__(self):
        return f"Node({self.name!r})"


def make_chain(length):
    nodes = [Node(i) for i in range(length)]
    for a, b in zip(nodes, nodes[1:]):
        a.successors = [b]
    return nodes


def reference_reachable(start, goal):
    """Independent iterative DFS used as an oracle."""
    seen = set()
    stack = [start]
    while stack:
        current = stack.pop()
        if current is goal:
            return True
        if current in seen:
            continue
        seen.add(current)
        stack.extend(current.successors)
    return False


# ---------- start/goal identity and trivial cases ----------

def test_start_is_goal_returns_true():
    n = Node("a")
    assert breadth_first_search(n, n) is True


def test_start_is_goal_even_with_successors():
    a = Node("a")
    b = Node("b")
    a.successors = [b]
    assert breadth_first_search(a, a) is True


def test_isolated_start_unreachable_goal_returns_false():
    a = Node("a")
    b = Node("b")
    assert breadth_first_search(a, b) is False


def test_return_type_is_bool():
    a = Node("a")
    b = Node("b")
    a.successors = [b]
    assert type(breadth_first_search(a, b)) is bool
    assert type(breadth_first_search(b, a)) is bool


def test_goal_none_not_in_graph_returns_false():
    a = Node("a")
    b = Node("b")
    a.successors = [b]
    assert breadth_first_search(a, None) is False


# ---------- direct and multi-hop reachability ----------

def test_direct_successor_reachable():
    a = Node("a")
    b = Node("b")
    a.successors = [b]
    assert breadth_first_search(a, b) is True


def test_edge_direction_matters():
    a = Node("a")
    b = Node("b")
    a.successors = [b]
    assert breadth_first_search(a, b) is True
    assert breadth_first_search(b, a) is False


def test_two_hop_chain_reachable():
    a, b, c = Node("a"), Node("b"), Node("c")
    a.successors = [b]
    b.successors = [c]
    assert breadth_first_search(a, c) is True
    assert breadth_first_search(c, a) is False


@pytest.mark.parametrize("length", [1, 2, 3, 5, 50, 500])
def test_chain_head_reaches_tail(length):
    chain = make_chain(length)
    assert breadth_first_search(chain[0], chain[-1]) is True


@pytest.mark.parametrize("length", [2, 3, 5, 50, 500])
def test_chain_tail_cannot_reach_head(length):
    chain = make_chain(length)
    assert breadth_first_search(chain[-1], chain[0]) is False


@pytest.mark.parametrize("length", [3, 10, 100])
def test_chain_every_interior_node_is_reachable(length):
    chain = make_chain(length)
    for k in range(length):
        assert breadth_first_search(chain[0], chain[k]) is True


# ---------- disconnected components ----------

def test_disconnected_components_not_mutually_reachable():
    a, b, c, d = Node("a"), Node("b"), Node("c"), Node("d")
    a.successors = [b]
    c.successors = [d]
    assert breadth_first_search(a, d) is False
    assert breadth_first_search(c, b) is False
    assert breadth_first_search(a, b) is True
    assert breadth_first_search(c, d) is True


def test_unreachable_goal_in_large_graph():
    chain = make_chain(300)
    lonely = Node("lonely")
    assert breadth_first_search(chain[0], lonely) is False
    assert breadth_first_search(lonely, chain[0]) is False


# ---------- cycles and self loops ----------

def test_cycle_goal_outside_cycle_returns_false():
    a, b, c = Node("a"), Node("b"), Node("c")
    a.successors = [b]
    b.successors = [a]
    assert breadth_first_search(a, c) is False


def test_cycle_goal_inside_cycle_reachable_from_every_member():
    a, b, c = Node("a"), Node("b"), Node("c")
    a.successors = [b]
    b.successors = [c]
    c.successors = [a]
    assert breadth_first_search(a, c) is True
    assert breadth_first_search(b, a) is True
    assert breadth_first_search(c, b) is True


def test_self_loop_does_not_reach_other_node():
    a, b = Node("a"), Node("b")
    a.successors = [a]
    assert breadth_first_search(a, b) is False


def test_self_loop_start_is_goal():
    a = Node("a")
    a.successors = [a]
    assert breadth_first_search(a, a) is True


def test_goal_behind_cycle_is_found():
    a, b, c, d = Node("a"), Node("b"), Node("c"), Node("d")
    a.successors = [b]
    b.successors = [a, c]
    c.successors = [d]
    assert breadth_first_search(a, d) is True


# ---------- structure that stresses the search frontier ----------

def test_diamond_reachable_only_forward():
    s, left, right, t = Node("s"), Node("l"), Node("r"), Node("t")
    s.successors = [left, right]
    left.successors = [t]
    right.successors = [t]
    assert breadth_first_search(s, t) is True
    assert breadth_first_search(t, s) is False


def test_goal_found_past_many_dead_ends():
    start = Node("start")
    dead_ends = [Node(f"dead{i}") for i in range(50)]
    mid = Node("mid")
    goal = Node("goal")
    start.successors = dead_ends + [mid]
    mid.successors = [goal]
    assert breadth_first_search(start, goal) is True


def test_goal_at_end_of_wide_fan_out():
    start = Node("start")
    leaves = [Node(i) for i in range(1000)]
    start.successors = leaves
    assert breadth_first_search(start, leaves[-1]) is True
    assert breadth_first_search(leaves[0], leaves[-1]) is False


def test_duplicate_successor_entries_are_harmless():
    a, b, c = Node("a"), Node("b"), Node("c")
    a.successors = [b, b]
    assert breadth_first_search(a, b) is True
    assert breadth_first_search(a, c) is False


def test_tuple_successors_are_supported():
    a, b = Node("a"), Node("b")
    a.successors = (b,)
    assert breadth_first_search(a, b) is True
    assert breadth_first_search(b, a) is False


def test_predecessors_attribute_is_ignored():
    a, b = Node("a"), Node("b")
    b.predecessors = [a]
    assert breadth_first_search(a, b) is False
    assert breadth_first_search(b, a) is False


# ---------- binary tree: every node reachability ----------

def make_binary_tree(depth):
    count = 2 ** (depth + 1) - 1
    nodes = [Node(i) for i in range(count)]
    for k in range(count):
        children = [c for c in (2 * k + 1, 2 * k + 2) if c < count]
        nodes[k].successors = [nodes[c] for c in children]
    return nodes


@pytest.mark.parametrize("target", range(15))
def test_binary_tree_root_reaches_every_node(target):
    tree = make_binary_tree(3)
    assert breadth_first_search(tree[0], tree[target]) is True


@pytest.mark.parametrize("source", range(1, 15))
def test_binary_tree_descendant_cannot_reach_root(source):
    tree = make_binary_tree(3)
    assert breadth_first_search(tree[source], tree[0]) is False


def test_binary_tree_leaves_are_mutually_unreachable():
    tree = make_binary_tree(3)
    leaves = tree[7:]
    assert breadth_first_search(leaves[0], leaves[1]) is False
    assert breadth_first_search(leaves[0], leaves[0]) is True


# ---------- side effects ----------

def test_does_not_mutate_successor_lists():
    a, b, c = Node("a"), Node("b"), Node("c")
    a.successors = [b]
    b.successors = [c, a]
    original_a = list(a.successors)
    original_b = list(b.successors)
    list_a = a.successors
    list_b = b.successors

    breadth_first_search(a, c)
    breadth_first_search(c, a)

    assert a.successors == original_a
    assert b.successors == original_b
    assert a.successors is list_a
    assert b.successors is list_b


def test_repeated_calls_are_independent():
    a, b = Node("a"), Node("b")
    a.successors = [b]
    first = breadth_first_search(a, b)
    second = breadth_first_search(a, b)
    third = breadth_first_search(b, a)
    assert first is True
    assert second is True
    assert third is False


# ---------- error conditions ----------

def test_start_without_successors_attribute_raises_when_expanded():
    start = object()
    goal = Node("goal")
    with pytest.raises(AttributeError):
        breadth_first_search(start, goal)


def test_start_without_successors_is_fine_when_it_is_goal():
    marker = object()
    assert breadth_first_search(marker, marker) is True


def test_node_without_successors_attribute_raises_when_reached():
    class Bare:
        pass

    a = Node("a")
    bare = Bare()
    a.successors = [bare]
    goal = Node("goal")
    with pytest.raises(AttributeError):
        breadth_first_search(a, goal)


# ---------- randomized cross-check against an oracle (fixed seed) ----------

def test_matches_reference_on_random_digraph():
    rng = random.Random(20240601)
    size = 60
    nodes = [Node(i) for i in range(size)]
    for n in nodes:
        targets = rng.sample(range(size), rng.randint(0, 3))
        n.successors = [nodes[t] for t in targets]

    results = []
    for i in range(0, size, 3):
        for j in range(0, size, 4):
            expected = reference_reachable(nodes[i], nodes[j])
            actual = breadth_first_search(nodes[i], nodes[j])
            assert actual is expected, f"mismatch for {i} -> {j}"
            results.append(expected)

    assert True in results
    assert False in results
