import pytest

from node import Node
from detect_cycle import detect_cycle


class Budget:
    """Limits successor reads so that a non-terminating version fails fast."""

    def __init__(self, limit):
        self.remaining = limit

    def spend(self):
        self.remaining -= 1
        if self.remaining < 0:
            raise AssertionError("too many successor reads: likely infinite loop")


class GuardedNode(Node):
    def __init__(self, value, budget):
        self._budget = budget
        self._next = None
        super().__init__(value)

    @property
    def successor(self):
        self._budget.spend()
        return self._next

    @successor.setter
    def successor(self, node):
        self._next = node


class AlwaysEqualNode(GuardedNode):
    def __eq__(self, other):
        return True

    __hash__ = object.__hash__


class FalsyNode(GuardedNode):
    def __bool__(self):
        return False


def build(length, cycle_to=None, cls=GuardedNode, value=None):
    budget = Budget(10 * length + 20)
    nodes = [cls(i if value is None else value, budget) for i in range(length)]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    if cycle_to is not None:
        nodes[-1].successor = nodes[cycle_to]
    return nodes


def test_none_head_is_not_cyclic():
    assert detect_cycle(None) is False


def test_single_plain_node_is_not_cyclic():
    assert detect_cycle(Node(1)) is False


def test_plain_self_loop_is_cyclic():
    node = Node(1)
    node.successor = node
    assert detect_cycle(node) is True


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 6, 7, 10, 11, 100, 101])
def test_acyclic_lists(length):
    nodes = build(length)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize(
    "length, cycle_to",
    [(length, start) for length in range(1, 9) for start in range(length)],
)
def test_every_small_cycle_shape(length, cycle_to):
    nodes = build(length, cycle_to)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize(
    "length, cycle_to",
    [
        (100, 0),
        (100, 50),
        (100, 98),
        (100, 99),
        (101, 1),
        (5000, 0),
        (5000, 2500),
        (5000, 4999),
    ],
)
def test_large_cyclic_lists(length, cycle_to):
    nodes = build(length, cycle_to)
    assert detect_cycle(nodes[0]) is True


def test_large_acyclic_list():
    nodes = build(5000)
    assert detect_cycle(nodes[0]) is False


def test_start_in_middle_of_acyclic_list():
    nodes = build(8)
    assert detect_cycle(nodes[3]) is False


def test_start_inside_cycle():
    nodes = build(8, cycle_to=3)
    assert detect_cycle(nodes[6]) is True


@pytest.mark.parametrize("length", [2, 3, 4, 7])
def test_repeated_values_do_not_imply_cycle(length):
    nodes = build(length, value="same")
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("length", [2, 3, 4, 5, 8])
def test_equal_but_distinct_nodes_are_not_a_cycle(length):
    nodes = build(length, cls=AlwaysEqualNode)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("length, cycle_to", [(1, 0), (4, 0), (5, 2)])
def test_cycle_with_custom_equality(length, cycle_to):
    nodes = build(length, cycle_to, cls=AlwaysEqualNode)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("length, cycle_to", [(1, 0), (4, 0), (5, 2)])
def test_falsy_nodes_with_cycle(length, cycle_to):
    nodes = build(length, cycle_to, cls=FalsyNode)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("length", [1, 2, 5])
def test_falsy_nodes_without_cycle(length):
    nodes = build(length, cls=FalsyNode)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("cycle_to", [None, 0, 2])
def test_list_is_not_modified(cycle_to):
    nodes = build(6, cycle_to)
    before = [(node._next, node.value) for node in nodes]
    detect_cycle(nodes[0])
    after = [(node._next, node.value) for node in nodes]
    assert all(
        old_next is new_next and old_value == new_value
        for (old_next, old_value), (new_next, new_value) in zip(before, after)
    )


@pytest.mark.parametrize("cycle_to, expected", [(None, False), (1, True)])
def test_repeated_calls_give_same_result(cycle_to, expected):
    nodes = build(5, cycle_to)
    first = detect_cycle(nodes[0])
    nodes[0]._budget.remaining = 100
    second = detect_cycle(nodes[0])
    assert (first, second) == (expected, expected)


@pytest.mark.parametrize("invalid", [5, "abc", object()])
def test_object_without_successor_raises(invalid):
    with pytest.raises(AttributeError):
        detect_cycle(invalid)
