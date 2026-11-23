"""Code analyzer: turns Python source into structured input for test generation.

The analysis is purely static: it uses ``ast.parse`` and never imports or
executes the code under analysis. For each top-level function it records the
signature, docstring, and structural hints (branches, loops, raised
exceptions, recursion, generators) that the prompt uses to point the LLM at
edge cases.
"""

import ast
from dataclasses import dataclass, field


@dataclass(frozen=True)
class FunctionInfo:
    """Static facts about one top-level function."""

    name: str
    signature: str
    docstring: str | None
    lineno: int
    end_lineno: int
    branches: int
    loops: int
    raises: list[str] = field(default_factory=list)
    is_generator: bool = False
    is_recursive: bool = False
    calls: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ModuleInfo:
    """Static facts about one module under test."""

    module_name: str
    source: str
    functions: list[FunctionInfo]
    imports: list[str]
    # Line numbers of module-level string literals that are not code
    # (QuixBugs keeps old versions and specs in them).
    string_literal_lines: set[int] = field(default_factory=set)

    def numbered_code(self) -> str:
        """The code with original line numbers, string literals left out."""
        lines = self.source.splitlines()
        return "\n".join(
            f"{i:4d} | {line}"
            for i, line in enumerate(lines, start=1)
            if i not in self.string_literal_lines
        ).rstrip()

    def public_functions(self) -> list[FunctionInfo]:
        return [f for f in self.functions if not f.name.startswith("_")]


class _BodyVisitor(ast.NodeVisitor):
    """Counts structure inside one function (not inside nested functions)."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.branches = 0
        self.loops = 0
        self.raises: list[str] = []
        self.is_generator = False
        self.is_recursive = False
        self.calls: set[str] = set()

    def visit_If(self, node: ast.If) -> None:
        self.branches += 1
        self.generic_visit(node)

    def visit_IfExp(self, node: ast.IfExp) -> None:
        self.branches += 1
        self.generic_visit(node)

    def visit_Match(self, node: ast.Match) -> None:
        self.branches += len(node.cases)
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp) -> None:
        self.branches += len(node.values) - 1
        self.generic_visit(node)

    def visit_Try(self, node: ast.Try) -> None:
        self.branches += len(node.handlers)
        self.generic_visit(node)

    def visit_For(self, node: ast.For) -> None:
        self.loops += 1
        self.generic_visit(node)

    def visit_While(self, node: ast.While) -> None:
        self.loops += 1
        self.generic_visit(node)

    def visit_comprehension(self, node: ast.comprehension) -> None:
        self.loops += 1
        self.branches += len(node.ifs)
        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:
        exc = node.exc
        if isinstance(exc, ast.Call):
            exc = exc.func
        self.raises.append(ast.unparse(exc) if exc is not None else "re-raise")
        self.generic_visit(node)

    def visit_Yield(self, node: ast.Yield) -> None:
        self.is_generator = True
        self.generic_visit(node)

    def visit_YieldFrom(self, node: ast.YieldFrom) -> None:
        self.is_generator = True
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name):
            self.calls.add(node.func.id)
            if node.func.id == self.name:
                self.is_recursive = True
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        # Nested functions: still count their structure (it is part of this
        # function's behaviour), but recursion into them is not recursion.
        self.generic_visit(node)


def _function_info(node: ast.FunctionDef) -> FunctionInfo:
    visitor = _BodyVisitor(node.name)
    for stmt in node.body:
        visitor.visit(stmt)
    return FunctionInfo(
        name=node.name,
        signature=f"def {node.name}({ast.unparse(node.args)})",
        docstring=ast.get_docstring(node),
        lineno=node.lineno,
        end_lineno=node.end_lineno or node.lineno,
        branches=visitor.branches,
        loops=visitor.loops,
        raises=visitor.raises,
        is_generator=visitor.is_generator,
        is_recursive=visitor.is_recursive,
        calls=sorted(visitor.calls),
    )


def analyze_source(source: str, module_name: str) -> ModuleInfo:
    """Statically analyze ``source``. Raises ``SyntaxError`` if it does not parse."""
    tree = ast.parse(source)
    functions = [_function_info(n) for n in tree.body if isinstance(n, ast.FunctionDef)]
    imports: list[str] = []
    literal_lines: set[int] = set()
    for node in tree.body:
        if isinstance(node, ast.Import | ast.ImportFrom):
            imports.append(ast.unparse(node))
        elif (
            isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
        ):
            literal_lines.update(
                range(node.lineno, (node.end_lineno or node.lineno) + 1)
            )
    return ModuleInfo(module_name, source, functions, imports, literal_lines)


def describe(info: ModuleInfo) -> str:
    """A short, human-readable analysis summary used in prompts."""
    parts = []
    for f in info.functions:
        facts = [f"{f.branches} branch point(s)", f"{f.loops} loop(s)"]
        if f.is_recursive:
            facts.append("recursive")
        if f.is_generator:
            facts.append("generator (returns an iterator; use list(...) to compare)")
        if f.raises:
            facts.append("raises " + ", ".join(sorted(set(f.raises))))
        parts.append(
            f"- {f.signature} (lines {f.lineno}-{f.end_lineno}): " + "; ".join(facts)
        )
    return "\n".join(parts)
