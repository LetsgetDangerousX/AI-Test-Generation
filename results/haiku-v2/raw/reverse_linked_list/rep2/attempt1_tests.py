import time

import pytest

from node import Node
from reverse_linked_list import reverse_linked_list


def build(values):
    """Build a singly-linked list from values and return its head (or None)."""
    head = None
    for value in reversed(values):
        head = Node(value, head)
    return head


def nodes_of(head, limit=1_000_000):
    """Collect nodes by walking successors. Fails instead of hanging on a cycle."""
    result = []
    current = head
    while current is not None:
        if len(result) >= limit:
            raise AssertionError("cycle detected or list unexpectedly long")
        result.append(current)
        current = current.successor
    return result


def values_of(head):
    return [n.value for n in nodes_of(head)]


# ---------------------------------------------------------------------------
# Empty and single-node inputs
# ---------------------------------------------------------------------------

def test_empty_list_returns_none():
    assert reverse_linked_list(None) is None


def test_single_node_returned_unchanged_identity():
    n = Node("only")
    result = reverse_linked_list(n)
    assert result is n


def test_single_node_successor_remains_none():
    n = Node(1)
    reverse_linked_list(n)
    assert n.successor is None


def test_single_node_value_preserved():
    n = Node(42)
    result = reverse_linked_list(n)
    assert result.value == 42


@pytest.mark.parametrize("value", [0, "", False, None, -1, 3.5])
def test_single_node_falsy_or_special_values_preserved(value):
    n = Node(value)
    result = reverse_linked_list(n)
    assert result is n
    assert result.value == value
    assert result.successor is None


def test_returns_node_instance_for_nonempty_input():
    result = reverse_linked_list(build([1, 2]))
    assert isinstance(result, Node)


# ---------------------------------------------------------------------------
# Value order
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "values",
    [
        [1, 2],
        [1, 2, 3],
        [1, 2, 3, 4],
        [1, 2, 3, 4, 5],
        ["a", "b", "c"],
        [0, 0, 0],
        [None, 1, None],
        [-1, -2, 3],
        [1.5, 2.5, 3.5],
        list(range(50)),
    ],
)
def test_values_are_reversed(values):
    head = build(values)
    new_head = reverse_linked_list(head)
    assert values_of(new_head) == list(reversed(values))


def test_two_element_list_exact_values():
    head = build(["x", "y"])
    new_head = reverse_linked_list(head)
    assert values_of(new_head) == ["y", "x"]


def test_palindrome_values_reverse_to_same_sequence():
    values = [1, 2, 3, 2, 1]
    new_head = reverse_linked_list(build(values))
    assert values_of(new_head) == values


def test_duplicate_values_preserved_in_count():
    values = [7, 7, 7, 1, 7]
    new_head = reverse_linked_list(build(values))
    result = values_of(new_head)
    assert result == [7, 1, 7, 7, 7]
    assert result.count(7) == 4
    assert result.count(1) == 1


# ---------------------------------------------------------------------------
# Structural pointer correctness
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("length", [2, 3, 4, 5, 10])
def test_new_head_is_original_tail(length):
    head = build(list(range(length)))
    original = nodes_of(head)
    new_head = reverse_linked_list(head)
    assert new_head is original[-1]


@pytest.mark.parametrize("length", [2, 3, 4, 5, 10])
def test_each_node_points_to_original_predecessor(length):
    head = build(list(range(length)))
    original = nodes_of(head)
    reverse_linked_list(head)
    # After reversal, original[i].successor should be original[i-1], and original[0] -> None.
    assert original[0].successor is None
    for i in range(1, length):
        assert original[i].successor is original[i - 1]


@pytest.mark.parametrize("length", [2, 3, 4, 5, 10])
def test_last_node_in_result_has_no_successor(length):
    new_head = reverse_linked_list(build(list(range(length))))
    nodes = nodes_of(new_head)
    assert nodes[-1].successor is None


def test_original_head_successor_becomes_none():
    a = Node("a")
    b = Node("b", a)
    head = b
    reverse_linked_list(head)
    # 'a' is the original tail and becomes the new head; 'b' was the old head.
    assert a.successor is b
    assert b.successor is None


def test_two_nodes_exact_pointer_structure():
    a = Node("a")
    b = Node("b", a)
    new_head = reverse_linked_list(b)
    assert new_head is a
    assert a.successor is b
    assert b.successor is None


def test_nodes_are_reused_not_copied():
    head = build([1, 2, 3, 4])
    before_ids = {id(n) for n in nodes_of(head)}
    new_head = reverse_linked_list(head)
    after_ids = {id(n) for n in nodes_of(new_head)}
    assert before_ids == after_ids


def test_node_values_unchanged_by_identity():
    head = build(["p", "q", "r"])
    original = nodes_of(head)
    value_by_id = {id(n): n.value for n in original}
    new_head = reverse_linked_list(head)
    for n in nodes_of(new_head):
        assert n.value == value_by_id[id(n)]


def test_length_preserved():
    values = list(range(13))
    new_head = reverse_linked_list(build(values))
    assert len(nodes_of(new_head)) == len(values)


def test_no_cycle_created_in_result():
    head = build([1, 2, 3, 4, 5])
    new_head = reverse_linked_list(head)
    # nodes_of raises if a cycle exists; a list of length 5 must terminate at 5.
    nodes = nodes_of(new_head, limit=5)
    assert len(nodes) == 5
    assert nodes[-1].successor is None


def test_old_head_becomes_tail_with_none_successor():
    head = build([1, 2, 3])
    reverse_linked_list(head)
    assert head.successor is None
    assert head.value == 1


# ---------------------------------------------------------------------------
# Involution and repeated application
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("values", [[1], [1, 2], [1, 2, 3], [5, 4, 3, 2, 1, 0]])
def test_double_reversal_restores_original_order(values):
    head = build(values)
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert values_of(twice) == values


def test_double_reversal_restores_original_head_identity():
    head = build([1, 2, 3])
    original_head = head
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert twice is original_head
    assert original_head.successor is not None


def test_reversing_palindrome_twice_is_stable():
    values = [1, 2, 3, 2, 1]
    head = build(values)
    once = reverse_linked_list(head)
    # Check the first reversal before the second one mutates the same list.
    assert values_of(once) == values
    twice = reverse_linked_list(once)
    assert values_of(twice) == values


def test_first_reversal_result_checked_before_second():
    head = build([1, 2, 3, 4])
    once = reverse_linked_list(head)
    assert values_of(once) == [4, 3, 2, 1]
    twice = reverse_linked_list(once)
    assert values_of(twice) == [1, 2, 3, 4]


# ---------------------------------------------------------------------------
# Scale and boundary values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("size", [100, 1000, 10000])
def test_large_list_reversed_correctly(size):
    values = list(range(size))
    start = time.perf_counter()
    new_head = reverse_linked_list(build(values))
    result = values_of(new_head)
    elapsed = time.perf_counter() - start
    assert result == list(reversed(values))
    assert elapsed < 2.0


def test_large_list_no_recursion_error():
    # Iterative implementation must handle lengths beyond the default recursion limit.
    size = 5000
    new_head = reverse_linked_list(build(list(range(size))))
    assert new_head.value == size - 1
    assert len(nodes_of(new_head, limit=size + 1)) == size


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_non_node_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        reverse_linked_list(5)


def test_string_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        reverse_linked_list("abc")
