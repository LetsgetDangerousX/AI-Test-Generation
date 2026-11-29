import pytest

from node import Node
from reverse_linked_list import reverse_linked_list


def build(values):
    """Build a singly-linked list of Node objects from a Python list; return the head."""
    head = None
    for value in reversed(values):
        head = Node(value, successor=head)
    return head


def nodes_of(head, limit=100000):
    """Return the list of Node objects reachable from head, in order."""
    result = []
    current = head
    while current is not None:
        assert len(result) < limit, "cycle detected or list unexpectedly long"
        result.append(current)
        current = current.successor
    return result


def values_of(head, limit=100000):
    """Return the values reachable from head, in order."""
    return [n.value for n in nodes_of(head, limit)]


# ---------------------------------------------------------------------------
# Empty and single-node lists
# ---------------------------------------------------------------------------

def test_empty_list_returns_none():
    assert reverse_linked_list(None) is None


def test_single_node_returns_same_node():
    head = Node(42)
    result = reverse_linked_list(head)
    assert result is head
    assert result.successor is None
    assert values_of(result) == [42]


@pytest.mark.parametrize("value", [0, None, False, "", -1, 3.5])
def test_single_node_with_falsy_or_unusual_value(value):
    head = Node(value)
    result = reverse_linked_list(head)
    assert result is head
    assert result.successor is None
    assert result.value == value


# ---------------------------------------------------------------------------
# Small lists: exact expected values
# ---------------------------------------------------------------------------

def test_two_nodes_are_swapped():
    head = build([1, 2])
    result = reverse_linked_list(head)
    assert values_of(result) == [2, 1]


def test_three_nodes_are_reversed():
    assert values_of(reverse_linked_list(build([1, 2, 3]))) == [3, 2, 1]


@pytest.mark.parametrize(
    "values",
    [
        [1, 2, 3, 4],
        [5, 4, 3, 2, 1],
        [-1, -2, 0, 1],
        ["a", "b", "c"],
        [1, 1, 2, 2, 1],
        [1, 2, 1],
        [[1], [2, 3]],
        [0, 0],
        [None, None],
        [None, 0, False, ""],
        [1.5, "x", None, (2, 3)],
    ],
)
def test_reverses_various_value_types(values):
    result = reverse_linked_list(build(values))
    assert values_of(result) == list(reversed(values))


@pytest.mark.parametrize("value", [0, None, False, ""])
def test_falsy_values_do_not_end_traversal(value):
    values = [value, value, value]
    result = reverse_linked_list(build(values))
    assert values_of(result) == [value, value, value]
    assert len(nodes_of(result)) == 3


# ---------------------------------------------------------------------------
# Structural properties: identity, pointers, mutation
# ---------------------------------------------------------------------------

def test_returned_head_is_original_tail():
    head = build([1, 2, 3, 4])
    original = nodes_of(head)
    result = reverse_linked_list(head)
    assert result is original[-1]


def test_original_head_becomes_new_tail():
    head = build([1, 2, 3])
    reverse_linked_list(head)
    assert head.successor is None


def test_nodes_are_relinked_not_copied():
    head = build([10, 20, 30, 40, 50])
    original = nodes_of(head)
    result = reverse_linked_list(head)
    reversed_nodes = nodes_of(result)
    assert len(reversed_nodes) == len(original)
    for a, b in zip(reversed_nodes, reversed(original)):
        assert a is b


def test_each_node_points_to_its_original_predecessor():
    head = build([1, 2, 3, 4, 5])
    original = nodes_of(head)
    result = reverse_linked_list(head)
    reversed_nodes = nodes_of(result)
    # In the reversed list, node at index i should point to the node that
    # originally preceded it, i.e. original[len-1-i] points to original[len-2-i].
    assert reversed_nodes[0] is original[-1]
    assert reversed_nodes[-1] is original[0]
    for i in range(1, len(reversed_nodes)):
        assert reversed_nodes[i].value == original[len(original) - 1 - i].value
        assert reversed_nodes[i - 1].successor is reversed_nodes[i]
    assert reversed_nodes[-1].successor is None


def test_result_is_not_the_input_head_for_multiple_nodes():
    head = build([1, 2])
    result = reverse_linked_list(head)
    assert result is not head


def test_node_values_are_unchanged():
    head = build([7, 8, 9])
    original_values = [n.value for n in nodes_of(head)]
    result = reverse_linked_list(head)
    assert sorted(values_of(result), key=repr) == sorted(original_values, key=repr)


def test_nodes_with_equal_values_remain_distinct_objects():
    head = build([5, 5, 5])
    original = nodes_of(head)
    result = reverse_linked_list(head)
    reversed_nodes = nodes_of(result)
    assert reversed_nodes[0] is original[2]
    assert reversed_nodes[1] is original[1]
    assert reversed_nodes[2] is original[0]


def test_no_cycle_is_introduced():
    head = build([1, 2, 3, 4, 5, 6])
    result = reverse_linked_list(head)
    # values_of raises an AssertionError if traversal exceeds the limit.
    assert values_of(result, limit=6) == [6, 5, 4, 3, 2, 1]


# ---------------------------------------------------------------------------
# Length and round-trip properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", list(range(0, 21)))
def test_length_is_preserved(n):
    values = list(range(n))
    result = reverse_linked_list(build(values))
    if n == 0:
        assert result is None
    else:
        assert len(nodes_of(result)) == n
    assert values_of(result) == list(reversed(values))


@pytest.mark.parametrize("values", [[], [1], [1, 2], [1, 2, 3], [3, 1, 4, 1, 5, 9, 2, 6]])
def test_double_reversal_restores_original_order(values):
    head = build(values)
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert values_of(twice) == values


def test_double_reversal_restores_original_head_identity():
    head = build([1, 2, 3, 4])
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert twice is head
    assert head.successor.value == 2


# ---------------------------------------------------------------------------
# Scale: guards against recursive implementations and quadratic behavior
# ---------------------------------------------------------------------------

def test_long_list_does_not_hit_recursion_limit():
    n = 10000
    values = list(range(n))
    result = reverse_linked_list(build(values))
    assert values_of(result, limit=n + 1) == list(reversed(values))


def test_long_list_head_and_tail_are_correct():
    n = 5000
    head = build(list(range(n)))
    original_tail = nodes_of(head)[-1]
    result = reverse_linked_list(head)
    assert result is original_tail
    assert result.value == n - 1
    assert head.successor is None


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_input", [5, object(), "abc"])
def test_non_node_truthy_input_raises_attribute_error(bad_input):
    with pytest.raises(AttributeError):
        reverse_linked_list(bad_input)
