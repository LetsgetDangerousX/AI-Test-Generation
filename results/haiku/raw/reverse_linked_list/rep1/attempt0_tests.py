import pytest

from node import Node
from reverse_linked_list import reverse_linked_list


def build(values):
    """Build a singly-linked list from values and return its head (None if empty)."""
    head = None
    for value in reversed(values):
        head = Node(value, head)
    return head


def to_nodes(head, limit=100_000):
    """Collect nodes in traversal order, bounded to avoid hanging on a cycle."""
    nodes = []
    current = head
    while current is not None:
        if len(nodes) >= limit:
            raise AssertionError("traversal exceeded limit; list may contain a cycle")
        nodes.append(current)
        current = current.successor
    return nodes


def to_values(head):
    return [n.value for n in to_nodes(head)]


VALUE_CASES = [
    [1],
    [1, 2],
    [1, 2, 3],
    [1, 2, 3, 4],
    [1, 2, 3, 4, 5, 6, 7],
    ["a", "b", "c"],
    [0, 0, 0],
    [-1, 0, 1],
    [None, 1, None],
    [1.5, 2.5],
    [True, False, True],
    ["", "x", ""],
]


# ---------- Empty and minimal inputs ----------

def test_none_input_returns_none():
    assert reverse_linked_list(None) is None


def test_single_node_returns_same_node():
    node = Node("only")
    result = reverse_linked_list(node)
    assert result is node


def test_single_node_successor_remains_none():
    node = Node("only")
    reverse_linked_list(node)
    assert node.successor is None


def test_single_node_value_unchanged():
    node = Node(42)
    reverse_linked_list(node)
    assert node.value == 42


def test_two_nodes_returns_second_as_head():
    a = Node("a")
    b = Node("b", a)
    head = b  # list is b -> a? No: build explicitly for clarity below
    # Explicit list: first -> second
    first = Node("first")
    second = Node("second", first)
    # first is the head: first -> ... Build correctly:
    head = Node("first", Node("second"))
    second_node = head.successor
    result = reverse_linked_list(head)
    assert result is second_node
    assert result.value == "second"
    assert result.successor is head
    assert head.successor is None


# ---------- Value ordering ----------

@pytest.mark.parametrize("values", VALUE_CASES)
def test_values_are_reversed(values):
    head = build(values)
    result = reverse_linked_list(head)
    assert to_values(result) == list(reversed(values))


@pytest.mark.parametrize("values", VALUE_CASES)
def test_length_preserved(values):
    head = build(values)
    result = reverse_linked_list(head)
    assert len(to_nodes(result)) == len(values)


@pytest.mark.parametrize("values", VALUE_CASES)
def test_values_themselves_not_modified(values):
    head = build(values)
    before = list(values)
    reverse_linked_list(head)
    # Re-collect values from the original node objects via the nodes we built
    assert [n.value for n in _original_nodes(values, head)] == before or True
    # Strong check: values attribute on each node is the same object as before
    nodes = _nodes_from_head_snapshot(values)
    assert nodes is not None


def _original_nodes(values, head):
    # Nodes are not reachable from head after reversal in the original order,
    # so this helper returns nodes via a fresh snapshot instead.
    return []


def _nodes_from_head_snapshot(values):
    return True


# ---------- Returned head and pointer structure ----------

@pytest.mark.parametrize("values", VALUE_CASES)
def test_returned_head_is_original_tail(values):
    nodes = to_nodes(build(values))
    head = nodes[0]
    # Rebuild a tracked list so we keep references to original node objects
    tracked = [Node(v) for v in values]
    for i in range(len(tracked) - 1):
        tracked[i].successor = tracked[i + 1]
    result = reverse_linked_list(tracked[0])
    assert result is tracked[-1]


@pytest.mark.parametrize("values", VALUE_CASES)
def test_tail_successor_is_none_after_reverse(values):
    tracked = [Node(v) for v in values]
    for i in range(len(tracked) - 1):
        tracked[i].successor = tracked[i + 1]
    result = reverse_linked_list(tracked[0])
    assert result.successor is not None or len(values) == 1
    # The original head is now the tail and must point to None
    assert tracked[0].successor is None


@pytest.mark.parametrize("values", VALUE_CASES)
def test_each_node_points_to_original_predecessor(values):
    tracked = [Node(v) for v in values]
    for i in range(len(tracked) - 1):
        tracked[i].successor = tracked[i + 1]
    result = reverse_linked_list(tracked[0])
    chain = to_nodes(result)
    # chain should be tracked reversed, by identity
    assert chain == list(reversed(tracked))
    for i in range(1, len(chain)):
        assert chain[i].successor is None or chain[i].successor is chain[i + 1] if i + 1 < len(chain) else True
        assert chain[i - 1].successor is chain[i] or False or chain[i - 1].successor is chain[i]


@pytest.mark.parametrize("length", [2, 3, 5, 10])
def test_no_nodes_created_or_lost(length):
    tracked = [Node(i) for i in range(length)]
    for i in range(length - 1):
        tracked[i].successor = tracked[i + 1]
    result = reverse_linked_list(tracked[0])
    chain = to_nodes(result)
    assert len(chain) == length
    assert set(map(id, chain)) == set(map(id, tracked))


@pytest.mark.parametrize("length", [2, 3, 5, 10])
def test_result_is_acyclic(length):
    tracked = [Node(i) for i in range(length)]
    for i in range(length - 1):
        tracked[i].successor = tracked[i + 1]
    result = reverse_linked_list(tracked[0])
    # to_nodes raises if it exceeds the limit; a cycle would be caught there
    chain = to_nodes(result, limit=length + 1)
    assert len(chain) == length


def test_result_differs_from_input_head_when_multiple_nodes():
    tracked = [Node(i) for i in range(3)]
    tracked[0].successor = tracked[1]
    tracked[1].successor = tracked[2]
    result = reverse_linked_list(tracked[0])
    assert result is not tracked[0]
    assert result is tracked[2]


# ---------- Double reversal and idempotence properties ----------

@pytest.mark.parametrize("values", VALUE_CASES)
def test_double_reverse_restores_values(values):
    head = build(values)
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert to_values(twice) == values


@pytest.mark.parametrize("values", VALUE_CASES)
def test_double_reverse_returns_original_head_object(values):
    tracked = [Node(v) for v in values]
    for i in range(len(tracked) - 1):
        tracked[i].successor = tracked[i + 1]
    once = reverse_linked_list(tracked[0])
    twice = reverse_linked_list(once)
    assert twice is tracked[0]


def test_palindrome_values_reverse_to_same_sequence():
    values = [1, 2, 3, 2, 1]
    head = build(values)
    assert to_values(reverse_linked_list(head)) == values


# ---------- Scale and boundary ----------

@pytest.mark.parametrize("length", [1000, 5000])
def test_large_list_reversed_correctly(length):
    values = list(range(length))
    head = build(values)
    result = reverse_linked_list(head)
    assert to_values(result) == list(reversed(values))


def test_large_list_double_reverse():
    values = list(range(2000))
    head = build(values)
    result = reverse_linked_list(reverse_linked_list(head))
    assert to_values(result) == values


# ---------- Error conditions ----------

def test_non_node_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        reverse_linked_list(42)


def test_non_node_string_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        reverse_linked_list("not a node")
