import pytest

from detect_cycle import detect_cycle
from node import Node


class Budget:
    def __init__(self, limit):
        self.remaining = limit

    def spend(self):
        self.remaining -= 1
        if self.remaining < 0:
            raise AssertionError("too many successor accesses; likely infinite loop")


class GuardedNode(Node):
    """Node that fails the test instead of letting a faulty loop hang."""

    def __init__(self, value=None, budget=None):
        self._budget = None
        super().__init__(value)
        self._budget = budget

    @property
    def successor(self):
        if self._budget is not None:
            self._budget.spend()
        return self._next

    @successor.setter
    def successor(self, other):
        self._next = other


class AlwaysEqualNode(GuardedNode):
    def __eq__(self, other):
        return True

    __hash__ = object.__hash__


class NeverEqualNode(GuardedNode):
    def __eq__(self, other):
        return False

    __hash__ = object.__hash__


class FalsyNode(GuardedNode):
    def __bool__(self):
        return False


def build(length, cycle_start=None, cls=GuardedNode, value=None):
    budget = Budget(20 * length + 20)
    nodes = [
        cls(i if value is None else value, budget=budget) for i in range(length)
    ]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    if cycle_start is not None:
        nodes[-1].successor = nodes[cycle_start]
    return nodes


def test_none_head_is_not_cyclic():
    assert detect_cycle(None) is False


def test_plain_single_node_is_not_cyclic():
    assert detect_cycle(Node(1)) is False


def test_plain_self_loop_is_cyclic():
    node = Node(1)
    node.successor = node
    assert detect_cycle(node) is True


def test_plain_two_node_list_is_not_cyclic():
    assert detect_cycle(Node(1, Node(2))) is False


def test_plain_two_node_cycle_is_cyclic():
    second = Node(2)
    first = Node(1, second)
    second.successor = first
    assert detect_cycle(first) is True


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 6, 7, 10, 11, 100, 101])
def test_linear_list_is_not_cyclic(length):
    assert detect_cycle(build(length)[0]) is False


@pytest.mark.parametrize(
    "length, cycle_start",
    [(length, start) for length in range(1, 10) for start in range(length)],
)
def test_every_small_cycle_shape_is_detected(length, cycle_start):
    assert detect_cycle(build(length, cycle_start)[0]) is True


@pytest.mark.parametrize(
    "length, cycle_start",
    [(1000, 0), (1000, 500), (1000, 998), (1000, 999), (10001, 1)],
)
def test_large_cycle_is_detected(length, cycle_start):
    assert detect_cycle(build(length, cycle_start)[0]) is True


@pytest.mark.parametrize("length", [10000, 10001])
def test_large_linear_list_is_not_cyclic(length):
    assert detect_cycle(build(length)[0]) is False


@pytest.mark.parametrize("length", [2, 3, 8, 9])
def test_equal_values_do_not_imply_cycle(length):
    assert detect_cycle(build(length, value="same")[0]) is False


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 8])
def test_nodes_comparing_equal_do_not_imply_cycle(length):
    assert detect_cycle(build(length, cls=AlwaysEqualNode)[0]) is False


@pytest.mark.parametrize("length, cycle_start", [(1, 0), (2, 0), (5, 2)])
def test_cycle_detected_by_identity_not_equality(length, cycle_start):
    head = build(length, cycle_start, cls=NeverEqualNode)[0]
    assert detect_cycle(head) is True


@pytest.mark.parametrize("length", [1, 2, 5])
def test_falsy_nodes_linear(length):
    assert detect_cycle(build(length, cls=FalsyNode)[0]) is False


@pytest.mark.parametrize("length, cycle_start", [(1, 0), (2, 0), (5, 2)])
def test_falsy_nodes_cyclic(length, cycle_start):
    assert detect_cycle(build(length, cycle_start, cls=FalsyNode)[0]) is True


def test_starting_inside_cycle_is_cyclic():
    nodes = build(6, 2)
    assert detect_cycle(nodes[4]) is True


def test_starting_midway_in_linear_list_is_not_cyclic():
    nodes = build(6)
    assert detect_cycle(nodes[3]) is False


@pytest.mark.parametrize("cycle_start", [None, 0, 3])
def test_list_is_not_modified(cycle_start):
    nodes = build(7, cycle_start)
    before_links = [n._next for n in nodes]
    before_values = [n.value for n in nodes]
    detect_cycle(nodes[0])
    assert all(n._next is old for n, old in zip(nodes, before_links))
    assert [n.value for n in nodes] == before_values


@pytest.mark.parametrize("cycle_start, expected", [(None, False), (2, True)])
def test_repeated_calls_give_same_result(cycle_start, expected):
    nodes = build(5, cycle_start)
    assert detect_cycle(nodes[0]) is expected
    nodes[0]._budget.remaining = 120
    assert detect_cycle(nodes[0]) is expected


def test_object_without_successor_attribute_raises():
    with pytest.raises(AttributeError):
        detect_cycle(object())
