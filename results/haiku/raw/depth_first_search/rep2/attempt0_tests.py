import pytest

from depth_first_search import depth_first_search
from node import Node


def make_node(value=None, successors=()):
    # Always build a fresh successors list so no state is shared between nodes.
    return Node(value=value, successors=list(successors))


def build_graph(names, edges):
    """Create named nodes and add directed edges (src -> dst) in order."""
    nodes = {name: make_node(name) for name in names}
    for src, dst in edges:
        nodes[src].successors.append(nodes[dst])
    return nodes


GRAPH_CASES = [
    pytest.param(["a"], [], "a", "a", True, id="start-is-goal-single-node"),
    pytest.param(["a", "b"], [], "a", "b", False, id="no-edges-distinct-nodes"),
    pytest.param(["a", "b"], [("a", "b")], "a", "b", True, id="direct-edge"),
    pytest.param(["a", "b"], [("b", "a")], "a", "b", False, id="reverse-edge-only"),
    pytest.param(["a", "b", "c"], [("a", "b"), ("b", "c")], "a", "c", True, id="two-hop-chain"),
    pytest.param(["a", "b", "c"], [("a", "b")], "a", "c", False, id="unreachable-third-node"),
    pytest.param(["a", "b", "c"], [("a", "b"), ("b", "c")], "c", "a", False, id="chain-reversed"),
    pytest.param(["a", "b"], [("a", "a")], "a", "b", False, id="self-loop-no-exit"),
    pytest.param(["a", "b"], [("a", "a")], "a", "a", True, id="self-loop-start-is-goal"),
    pytest.param(["a", "b", "c"], [("a", "b"), ("b", "a"), ("b", "c")], "a", "c", True, id="cycle-then-exit"),
    pytest.param(["a", "b", "c"], [("a", "b"), ("b", "a")], "a", "c", False, id="cycle-no-exit"),
    pytest.param(["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "a")], "b", "a", True, id="ring-from-middle"),
    pytest.param(
        ["a", "b", "c", "d"],
        [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")],
        "a", "d", True, id="diamond-reachable",
    ),
    pytest.param(
        ["a", "b", "c", "d"],
        [("a", "b"), ("a", "c"), ("c", "d")],
        "a", "d", True, id="dead-end-branch-explored-first",
    ),
    pytest.param(
        ["a", "b", "c"],
        [("a", "b"), ("a", "c")],
        "b", "c", False, id="siblings-not-reachable",
    ),
    pytest.param(
        ["a", "b", "c", "d"],
        [("a", "b"), ("c", "d")],
        "a", "d", False, id="disconnected-components",
    ),
    pytest.param(
        ["a", "b", "c", "d"],
        [("a", "b"), ("b", "c"), ("c", "d"), ("d", "b")],
        "a", "d", True, id="goal-inside-cycle-reached",
    ),
]


@pytest.mark.parametrize("names, edges, start, goal, expected", GRAPH_CASES)
def test_reachability_on_small_graphs(names, edges, start, goal, expected):
    nodes = build_graph(names, edges)
    assert depth_first_search(nodes[start], nodes[goal]) is expected


def test_returns_true_exactly_bool_when_reachable():
    a, b = make_node("a"), make_node("b")
    a.successors.append(b)
    result = depth_first_search(a, b)
    assert result is True


def test_returns_false_exactly_bool_when_unreachable():
    a, b = make_node("a"), make_node("b")
    result = depth_first_search(a, b)
    assert result is False


def test_goal_matched_by_identity_not_value_equality():
    a = make_node("a")
    twin = make_node("a")  # same value, different object
    a.successors.append(twin)
    goal = make_node("a")  # same value again, never linked
    assert depth_first_search(a, goal) is False


def test_twin_node_linked_is_not_the_goal():
    a = make_node("a")
    linked = make_node("x")
    other = make_node("x")  # equal value, different identity
    a.successors.append(linked)
    assert depth_first_search(a, other) is False


def test_identity_match_on_linked_goal_object():
    a = make_node("a")
    goal = make_node("g")
    a.successors.append(goal)
    assert depth_first_search(a, goal) is True


def test_start_without_successors_and_not_goal_is_false():
    start = make_node("s")
    goal = make_node("g")
    assert depth_first_search(start, goal) is False


def test_start_is_goal_with_no_successors():
    solo = make_node("solo")
    assert depth_first_search(solo, solo) is True


def test_goal_found_when_it_is_last_of_wide_fanout():
    start = make_node("start")
    dead_ends = [make_node(f"d{i}") for i in range(1000)]
    goal = make_node("goal")
    start.successors.extend(dead_ends + [goal])
    assert depth_first_search(start, goal) is True


def test_goal_not_found_in_wide_fanout():
    start = make_node("start")
    start.successors.extend(make_node(f"d{i}") for i in range(1000))
    goal = make_node("goal")
    assert depth_first_search(start, goal) is False


def test_long_chain_goal_at_end_is_reachable():
    chain = [make_node(i) for i in range(100)]
    for left, right in zip(chain, chain[1:]):
        left.successors.append(right)
    assert depth_first_search(chain[0], chain[-1]) is True


def test_long_chain_goal_outside_is_unreachable():
    chain = [make_node(i) for i in range(100)]
    for left, right in zip(chain, chain[1:]):
        left.successors.append(right)
    outside = make_node("outside")
    assert depth_first_search(chain[0], outside) is False


def test_large_ring_terminates_when_goal_absent():
    ring = [make_node(i) for i in range(50)]
    for i, n in enumerate(ring):
        n.successors.append(ring[(i + 1) % len(ring)])
    absent = make_node("absent")
    assert depth_first_search(ring[0], absent) is False


def test_large_ring_finds_goal_on_ring():
    ring = [make_node(i) for i in range(50)]
    for i, n in enumerate(ring):
        n.successors.append(ring[(i + 1) % len(ring)])
    assert depth_first_search(ring[0], ring[-1]) is True


def test_dense_complete_graph_without_goal_is_false():
    nodes = [make_node(i) for i in range(30)]
    for n in nodes:
        n.successors.extend(m for m in nodes if m is not n)
    absent = make_node("absent")
    assert depth_first_search(nodes[0], absent) is False


def test_repeated_calls_with_reachable_goal_stay_true():
    a, b = make_node("a"), make_node("b")
    a.successors.append(b)
    assert depth_first_search(a, b) is True
    assert depth_first_search(a, b) is True


def test_no_state_leaks_between_calls():
    a, b, c = make_node("a"), make_node("b"), make_node("c")
    a.successors.append(b)
    assert depth_first_search(a, b) is True
    assert depth_first_search(a, c) is False
    assert depth_first_search(a, b) is True


def test_does_not_mutate_graph_structure():
    names = ["a", "b", "c", "d"]
    edges = [("a", "b"), ("b", "c"), ("c", "a"), ("a", "d")]
    nodes = build_graph(names, edges)
    before = {name: [id(x) for x in n.successors] for name, n in nodes.items()}
    depth_first_search(nodes["a"], nodes["c"])
    depth_first_search(nodes["a"], make_node("missing"))
    after = {name: [id(x) for x in n.successors] for name, n in nodes.items()}
    assert after == before


def test_node_without_successors_attribute_raises_attribute_error():
    class NoSuccessors:
        pass

    with pytest.raises(AttributeError):
        depth_first_search(NoSuccessors(), make_node("goal"))
