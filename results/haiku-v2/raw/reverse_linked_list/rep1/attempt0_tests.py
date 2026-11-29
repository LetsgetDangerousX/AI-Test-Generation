import random

import pytest

from node import Node
from reverse_linked_list import reverse_linked_list

MAX_STEPS = 100_000


def build(values):
    """Build a singly-linked list from values; return (head, nodes) with nodes in order."""
    nodes = [Node(v) for v in values]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    return (nodes[0] if nodes else None), nodes


def traverse(head):
    """Return the nodes reachable from head, in order. Fails if the list appears cyclic."""
    result = []
    current = head
    while current is not None:
        if len(result) >= MAX_STEPS:
            raise AssertionError("list appears to be cyclic or unreasonably long")
        result.append(current)
        current = current.successor
    return result


def values_of(head):
    return [n.value for n in traverse(head)]


# ---------------------------------------------------------------------------
# Empty and single-node inputs
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Small lists
# ---------------------------------------------------------------------------

def test_two_nodes_head_is_former_tail():
    head, nodes = build(["a", "b"])
    result = reverse_linked_list(head)
    assert result is nodes[1]


def test_two_nodes_pointers_swapped():
    head, nodes = build(["a", "b"])
    reverse_linked_list(head)
    assert nodes[1].successor is nodes[0]
    assert nodes[0].successor is None


def test_three_nodes_exact_order():
    head, _ = build([1, 2, 3])
    result = reverse_linked_list(head)
    assert values_of(result) == [3, 2, 1]


def test_three_nodes_returned_head_is_last_original_node():
    head, nodes = build([1, 2, 3])
    result = reverse_linked_list(head)
    assert result is nodes[2]


def test_three_nodes_middle_node_links_correctly():
    head, nodes = build([1, 2, 3])
    reverse_linked_list(head)
    assert nodes[1].successor is nodes[0]
    assert nodes[2].successor is nodes[1]
    assert nodes[0].successor is None


# ---------------------------------------------------------------------------
# Parametrized general cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "values, expected",
    [
        ([1, 2], [2, 1]),
        ([1, 2, 3, 4], [4, 3, 2, 1]),
        ([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]),
        (list(range(10)), list(range(9, -1, -1))),
        (["x", "y", "z"], ["z", "y", "x"]),
    ],
)
def test_values_reversed_exactly(values, expected):
    head, _ = build(values)
    result = reverse_linked_list(head)
    assert values_of(result) == expected


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 8, 16, 100])
def test_each_pointer_points_to_original_predecessor(length):
    head, nodes = build(list(range(length)))
    reverse_linked_list(head)
    # After reversal, nodes[i].successor should be nodes[i-1], and nodes[0] should be the tail.
    assert nodes[0].successor is None
    for i in range(1, length):
        assert nodes[i].successor is nodes[i - 1]


@pytest.mark.parametrize("length", [1, 2, 3, 7, 50])
def test_old_head_becomes_tail_with_none_successor(length):
    head, nodes = build(list(range(length)))
    reverse_linked_list(head)
    assert nodes[0].successor is None


@pytest.mark.parametrize("length", [1, 2, 3, 7, 50])
def test_returned_head_is_original_tail(length):
    head, nodes = build(list(range(length)))
    result = reverse_linked_list(head)
    assert result is nodes[-1]


# ---------------------------------------------------------------------------
# Structural invariants
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("length", [1, 2, 3, 10])
def test_no_nodes_added_or_lost(length):
    head, nodes = build(list(range(length)))
    result = reverse_linked_list(head)
    reachable = traverse(result)
    assert len(reachable) == length
    assert {id(n) for n in reachable} == {id(n) for n in nodes}


@pytest.mark.parametrize("length", [2, 3, 10])
def test_result_is_acyclic_and_terminates(length):
    head, _ = build(list(range(length)))
    result = reverse_linked_list(head)
    # traverse raises if a cycle is present
    assert len(traverse(result)) == length


def test_result_last_node_has_none_successor_after_reversal():
    head, nodes = build([1, 2, 3, 4])
    result = reverse_linked_list(head)
    last = traverse(result)[-1]
    assert last.successor is None


def test_reverse_does_not_change_node_values():
    head, nodes = build(["a", "b", "c"])
    reverse_linked_list(head)
    assert [n.value for n in nodes] == ["a", "b", "c"]


def test_values_are_identical_objects_after_reversal():
    payload = object()
    head = Node(payload)
    head.successor = Node("tail")
    result = reverse_linked_list(head)
    assert result.successor.value is payload


# ---------------------------------------------------------------------------
# Falsy and unusual values must not stop traversal early
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "values",
    [
        [0, 0, 0],
        [None, None, None],
        ["", "", ""],
        [False, 0, None],
        [[], {}, ()],
    ],
)
def test_falsy_values_do_not_terminate_early(values):
    head, _ = build(values)
    result = reverse_linked_list(head)
    reversed_values = values_of(result)
    assert len(reversed_values) == len(values)
    assert reversed_values == list(reversed(values))


def test_zero_value_head_and_tail():
    head, nodes = build([0, 1, 0])
    result = reverse_linked_list(head)
    assert values_of(result) == [0, 1, 0]
    assert result is nodes[2]


# ---------------------------------------------------------------------------
# Idempotence / involution
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("length", [1, 2, 3, 6])
def test_reversing_twice_restores_original_order(length):
    values = list(range(length))
    head, _ = build(values)
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert values_of(twice) == values


def test_reversing_twice_restores_original_head_identity():
    head, nodes = build([1, 2, 3, 4])
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert twice is head


def test_reversing_twice_restores_original_successor_links():
    head, nodes = build([1, 2, 3, 4])
    once = reverse_linked_list(head)
    reverse_linked_list(once)
    for current, following in zip(nodes, nodes[1:]):
        assert current.successor is following
    assert nodes[-1].successor is None


# ---------------------------------------------------------------------------
# Sublists and independence
# ---------------------------------------------------------------------------

def test_reversing_a_suffix_leaves_prefix_alone():
    head, nodes = build([1, 2, 3, 4])
    # Reverse only the suffix starting at nodes[1]; the prefix node 0 still points to nodes[1].
    result = reverse_linked_list(nodes[1])
    assert result is nodes[3]
    assert nodes[0].successor is nodes[1]
    assert values_of(result) == [4, 3, 2]


def test_two_independent_lists_do_not_interfere():
    head_a, nodes_a = build([1, 2, 3])
    head_b, nodes_b = build(["x", "y"])
    reverse_linked_list(head_a)
    assert values_of(head_b) == ["x", "y"]
    assert nodes_b[0].successor is nodes_b[1]


def test_reversing_one_list_then_another():
    head_a, _ = build([1, 2, 3])
    head_b, _ = build([4, 5, 6])
    assert values_of(reverse_linked_list(head_a)) == [3, 2, 1]
    assert values_of(reverse_linked_list(head_b)) == [6, 5, 4]


# ---------------------------------------------------------------------------
# Larger inputs and deterministic pseudo-random data
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", [0, 1, 1234, 98765])
def test_random_values_fixed_seed(seed):
    rng = random.Random(seed)
    values = [rng.randint(-1000, 1000) for _ in range(rng.randint(1, 60))]
    head, _ = build(values)
    result = reverse_linked_list(head)
    assert values_of(result) == list(reversed(values))


def test_long_list_ten_thousand_nodes():
    values = list(range(10_000))
    head, nodes = build(values)
    result = reverse_linked_list(head)
    assert result is nodes[-1]
    assert values_of(result) == list(reversed(values))


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_integer_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        reverse_linked_list(5)


def test_string_input_raises_attribute_error():
    # A non-empty string is truthy, so the loop body runs and .successor is missing.
    with pytest.raises(AttributeError):
        reverse_linked_list("abc")


def test_object_without_successor_attribute_raises():
    class Plain:
        pass

    with pytest.raises(AttributeError):
        reverse_linked_list(Plain())


def test_invalid_input_does_not_return_silently_for_nonempty_nonnode():
    # Guards against implementations that swallow errors and return None.
    with pytest.raises(AttributeError):
        reverse_linked_list(3.14)


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------

def test_return_type_is_node_for_nonempty_input():
    head, _ = build([1, 2])
    assert isinstance(reverse_linked_list(head), Node)


def test_return_type_is_none_for_empty_input():
    assert reverse_linked_list(None) is None
