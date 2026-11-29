"""Tests for breadth_first_search.breadth_first_search."""

import random
import threading

import pytest

from breadth_first_search import breadth_first_search


class GNode:
    """Plain digraph node with identity-based equality and an explicit successors list."""

    def __init__(self, name):
        self.name = name
        self.successors = []

    def __repr__(self):
        return f"GNode({self.name!r})"


class ValueNode:
    """Node whose equality is by value, used to check that goal matching uses identity."""

    def __init__(self, value):
        self.value = value
        self.successors = []

    def __eq__(self, other):
        return isinstance(other, ValueNode) and other.value == self.value

    def __hash__(self):
        return hash(self.value)


class ExplodingNode:
    """Node that fails the test if its successors are ever accessed (i.e. it was expanded)."""

    def __init__(self, name):
        self.name = name

    @property
    def successors(self):
        raise AssertionError("node was expanded but the search should have stopped before it")


class InfiniteChain:
    """Node that lazily produces an infinite chain of fresh successors."""

    def __init__(self, depth):
        self.depth = depth
        self._next = None

    @property
    def successors(self):
        if self._next is None:
            self._next = [InfiniteChain(self.depth + 1)]
        return self._next


def build_graph(adj):
    """Build GNode objects from an adjacency dict mapping names to lists of names."""
    nodes = {}

    def get(name):
        if name not in nodes:
            nodes[name] = GNode(name)
        return nodes[name]

    for name, targets in adj.items():
        get(name)
        for target in targets:
            get(target)
    for name, targets in adj.items():
        get(name).successors = [get(t) for t in targets]
    return nodes


def reachable(adj, start, goal):
    graph = build_graph(adj)
    return breadth_first_search(graph[start], graph[goal])


def oracle(adj, start, goal):
    """Independent reference reachability check (iterative DFS)."""
    seen = {start}
    stack = [start]
    while stack:
        current = stack.pop()
        if current == goal:
            return True
        for target in adj.get(current, []):
            if target not in seen:
                seen.add(target)
                stack.append(target)
    return False


def call_with_timeout(func, *args, timeout=1.0):
    """Run func in a daemon thread and fail if it does not finish within timeout seconds."""
    outcome = {}

    def target():
        try:
            outcome["value"] = func(*args)
        except BaseException as exc:  # re-raised in the main thread below
            outcome["error"] = exc

    worker = threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(timeout)
    if worker.is_alive():
        pytest.fail(f"call did not terminate within {timeout} second(s)")
    if "error" in outcome:
        raise outcome["error"]
    return outcome["value"]


@pytest.mark.parametrize(
    "adj, start, goal, expected",
    [
        pytest.param({"a": ["b"]}, "a", "b", True, id="direct-edge"),
        pytest.param({"a": ["b"]}, "b", "a", False, id="edge-is-directed"),
        pytest.param({"a": ["b"], "b": ["c"], "c": ["d"]}, "a", "d", True, id="chain-forward"),
        pytest.param({"a": ["b"], "b": ["c"], "c": ["d"]}, "d", "a", False, id="chain-backward"),
        pytest.param(
            {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": ["e"]}, "a", "e", True, id="diamond"
        ),
        pytest.param({"a": ["b"], "c": ["d"]}, "a", "d", False, id="disconnected-components"),
        pytest.param({"c": ["d"], "a": ["b"]}, "c", "d", True, id="second-component-reachable"),
        pytest.param({"a": ["a"], "b": []}, "a", "b", False, id="self-loop-no-exit"),
        pytest.param({"a": ["b"], "b": ["c"], "c": ["a", "d"]}, "b", "d", True, id="exit-from-cycle"),
        pytest.param({"a": ["b"], "b": ["a"], "c": []}, "a", "c", False, id="cycle-unreachable-goal"),
        pytest.param({"a": []}, "a", "a", True, id="start-is-goal-no-edges"),
        pytest.param({"a": ["b"], "b": ["a"]}, "a", "a", True, id="start-is-goal-in-cycle"),
        pytest.param({"a": ["b", "b", "b"], "b": []}, "a", "b", True, id="duplicate-successors"),
        pytest.param({"a": [], "b": []}, "a", "b", False, id="isolated-nodes"),
        pytest.param(
            {"a": ["b", "x"], "b": ["c"], "c": ["d"], "x": []}, "a", "d", True, id="deep-goal-with-side-branch"
        ),
    ],
)
def test_reachability_small_graphs(adj, start, goal, expected):
    assert reachable(adj, start, goal) is expected


def test_start_equal_to_goal_returns_true_without_successors():
    graph = build_graph({"a": []})
    assert breadth_first_search(graph["a"], graph["a"]) is True


def test_goal_matched_by_identity_not_value_equality():
    start = ValueNode("x")
    start.successors = [ValueNode("y")]
    equal_but_distinct = ValueNode("y")
    assert breadth_first_search(start, equal_but_distinct) is False


def test_goal_matched_when_same_object_with_value_equality_defined():
    start = ValueNode("x")
    target = ValueNode("y")
    start.successors = [target]
    assert breadth_first_search(start, target) is True


def test_none_goal_unreachable_returns_false():
    a = GNode("a")
    assert breadth_first_search(a, None) is False


def test_none_start_and_none_goal_match():
    assert breadth_first_search(None, None) is True


@pytest.mark.parametrize("bad_start", [None, object()], ids=["none", "plain-object"])
def test_start_without_successors_raises_attribute_error(bad_start):
    goal = GNode("goal")
    with pytest.raises(AttributeError):
        breadth_first_search(bad_start, goal)


def test_search_stops_once_goal_is_dequeued():
    start = GNode("start")
    goal = GNode("goal")
    # The trap sits after the goal in BFS order, so it must never be expanded.
    start.successors = [goal, ExplodingNode("trap")]
    assert breadth_first_search(start, goal) is True


def test_goal_node_itself_is_not_expanded():
    start = GNode("start")
    goal = ExplodingNode("goal")
    start.successors = [goal]
    assert breadth_first_search(start, goal) is True


def test_finds_goal_beside_infinite_branch():
    start = GNode("start")
    a = GNode("a")
    b = GNode("b")
    goal = GNode("goal")
    start.successors = [InfiniteChain(0), a]
    a.successors = [b]
    b.successors = [goal]
    assert call_with_timeout(breadth_first_search, start, goal) is True


def test_cycle_without_goal_terminates_false():
    adj = {"a": ["b"], "b": ["c"], "c": ["a"], "d": []}
    assert call_with_timeout(reachable, adj, "a", "d") is False


def test_self_loop_terminates_false():
    adj = {"a": ["a"], "z": []}
    assert call_with_timeout(reachable, adj, "a", "z") is False


def test_long_chain_reaches_far_end():
    n = 2000
    adj = {i: [i + 1] for i in range(n)}
    adj[n] = []
    assert call_with_timeout(reachable, adj, 0, n) is True


def test_long_chain_reverse_direction_false():
    n = 2000
    adj = {i: [i + 1] for i in range(n)}
    adj[n] = []
    assert call_with_timeout(reachable, adj, n, 0) is False


def test_wide_fanout_goal_last_and_leaf_cannot_reach_root():
    leaves = [f"leaf{i}" for i in range(1000)]
    adj = {"root": leaves}
    assert reachable(adj, "root", "leaf999") is True
    assert reachable(adj, "leaf0", "root") is False


def test_graph_is_not_mutated():
    adj = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": ["a"], "e": []}
    graph = build_graph(adj)
    before = {name: list(node.successors) for name, node in graph.items()}
    breadth_first_search(graph["a"], graph["e"])
    after = {name: list(node.successors) for name, node in graph.items()}
    assert after == before


def test_repeated_calls_are_independent():
    graph = build_graph({"a": ["b"], "b": [], "c": ["a"]})
    assert breadth_first_search(graph["a"], graph["b"]) is True
    assert breadth_first_search(graph["b"], graph["a"]) is False
    assert breadth_first_search(graph["c"], graph["b"]) is True
    assert breadth_first_search(graph["a"], graph["b"]) is True


def test_successors_as_tuple_supported():
    a = GNode("a")
    b = GNode("b")
    a.successors = (b,)
    assert breadth_first_search(a, b) is True


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_matches_reference_on_random_graphs(seed):
    rng = random.Random(seed)
    names = [f"n{i}" for i in range(120)]
    adj = {
        name: [rng.choice(names) for _ in range(rng.randint(0, 2))]
        for name in names
    }
    graph = build_graph(adj)
    for _ in range(40):
        start = rng.choice(names)
        goal = rng.choice(names)
        expected = oracle(adj, start, goal)
        assert breadth_first_search(graph[start], graph[goal]) is expected, (start, goal)
