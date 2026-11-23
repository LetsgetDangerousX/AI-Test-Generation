"""Mutation analysis: small, deterministic faults injected into a program.

QuixBugs has one real bug per program, which strong suites all detect. Mutants
give a finer measure: the mutation score is the fraction of mutants that at
least one valid test kills (fails on). Mutants are generated statically with
``ast``; nothing here executes code.

Operators (one change per mutant, inside function bodies only):
    AOR  arithmetic operator replacement   a + b  ->  a - b
    ROR  relational operator replacement   a < b  ->  a <= b
    LCR  logical connector replacement     a and b  ->  a or b
    UOD  unary operator deletion           not x  ->  x
    CRP  integer constant replacement      k  ->  k + 1
    SDL  statement deletion                x = f(y)  ->  pass

Some mutants are equivalent (behave exactly like the original); every approach
faces the same set, and the analysis also reports a score relative to the
mutants that any suite kills.
"""

import ast
import copy
import random
import zlib
from dataclasses import dataclass

AOR = {
    ast.Add: ast.Sub,
    ast.Sub: ast.Add,
    ast.Mult: ast.Add,
    ast.Div: ast.Mult,
    ast.FloorDiv: ast.Mult,
    ast.Mod: ast.FloorDiv,
    ast.Pow: ast.Mult,
    ast.LShift: ast.RShift,
    ast.RShift: ast.LShift,
    ast.BitAnd: ast.BitOr,
    ast.BitOr: ast.BitAnd,
    ast.BitXor: ast.BitAnd,
}
ROR = {
    ast.Lt: ast.LtE,
    ast.LtE: ast.Lt,
    ast.Gt: ast.GtE,
    ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
    ast.Is: ast.IsNot,
    ast.IsNot: ast.Is,
    ast.In: ast.NotIn,
    ast.NotIn: ast.In,
}
LCR = {ast.And: ast.Or, ast.Or: ast.And}
# Simple statements SDL may replace with `pass`.
SDL = (
    ast.Assign,
    ast.AugAssign,
    ast.AnnAssign,
    ast.Expr,
    ast.Return,
    ast.Break,
    ast.Continue,
)


def _is_docstring(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


@dataclass(frozen=True)
class Mutant:
    """One mutated version of a module."""

    id: str
    operator: str
    lineno: int
    description: str
    source: str


def _sites(tree: ast.Module) -> list[tuple[int, str, str]]:
    """(node index in walk order, operator, description) for every site."""
    sites = []
    in_function = set()
    for fn in tree.body:
        if isinstance(fn, ast.FunctionDef):
            in_function.update(id(n) for n in ast.walk(fn))
    for i, node in enumerate(ast.walk(tree)):
        if id(node) not in in_function:
            continue
        if isinstance(node, SDL) and not _is_docstring(node):
            sites.append((i, "SDL", f"delete {type(node).__name__.lower()}"))
        if isinstance(node, ast.BinOp | ast.AugAssign) and type(node.op) in AOR:
            new = AOR[type(node.op)].__name__
            sites.append((i, "AOR", f"{type(node.op).__name__} -> {new}"))
        elif isinstance(node, ast.Compare):
            for k, op in enumerate(node.ops):
                if type(op) in ROR:
                    new = ROR[type(op)].__name__
                    sites.append((i, f"ROR:{k}", f"{type(op).__name__} -> {new}"))
        elif isinstance(node, ast.BoolOp):
            new = LCR[type(node.op)].__name__
            sites.append((i, "LCR", f"{type(node.op).__name__} -> {new}"))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            sites.append((i, "UOD", "delete not"))
        elif (
            isinstance(node, ast.Constant)
            and isinstance(node.value, int)
            and not isinstance(node.value, bool)
        ):
            sites.append((i, "CRP", f"{node.value} -> {node.value + 1}"))
    return sites


class _Apply(ast.NodeTransformer):
    """Applies one mutation to the node at a given walk index."""

    def __init__(self, target: ast.AST, operator: str) -> None:
        self.target = target
        self.operator = operator

    def visit(self, node: ast.AST) -> ast.AST:
        if node is not self.target:
            return self.generic_visit(node)
        op = self.operator
        if op == "SDL":
            return ast.Pass()
        if op == "AOR":
            node.op = AOR[type(node.op)]()
        elif op.startswith("ROR:"):
            k = int(op.split(":")[1])
            node.ops[k] = ROR[type(node.ops[k])]()
        elif op == "LCR":
            node.op = LCR[type(node.op)]()
        elif op == "UOD":
            return node.operand
        elif op == "CRP":
            node.value = node.value + 1
        return node


def generate_mutants(source: str, max_mutants: int, seed: int) -> list[Mutant]:
    """All distinct mutants of ``source``, sampled down to ``max_mutants``.

    Deterministic for a given (source, max_mutants, seed).
    """
    tree = ast.parse(source)
    original = ast.unparse(tree)
    mutants: list[Mutant] = []
    seen = {original}
    for index, operator, description in _sites(tree):
        copied = copy.deepcopy(tree)
        target = list(ast.walk(copied))[index]
        lineno = getattr(target, "lineno", 0)
        mutated = ast.fix_missing_locations(_Apply(target, operator).visit(copied))
        text = ast.unparse(mutated)
        if text in seen:
            continue
        seen.add(text)
        kind = operator.split(":")[0]
        mutants.append(
            Mutant(f"m{len(mutants):03d}", kind, lineno, description, text + "\n")
        )
    if max_mutants and len(mutants) > max_mutants:
        rng = random.Random(seed ^ zlib.crc32(source.encode()))
        mutants = sorted(rng.sample(mutants, max_mutants), key=lambda m: m.id)
    return mutants
