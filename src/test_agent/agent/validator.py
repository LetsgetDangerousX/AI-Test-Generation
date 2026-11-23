"""Static test validator: cheap checks on generated test code before running it.

This is a quality filter that gives the feedback loop early, precise errors.
It is NOT a security boundary; isolation comes from the sandbox runner.
"""

import ast
import sys
from dataclasses import dataclass, field

# Third-party modules available inside the sandbox image.
SANDBOX_PACKAGES = {"pytest", "_pytest"}


@dataclass(frozen=True)
class ValidationResult:
    """Outcome of static validation."""

    ok: bool
    errors: list[str] = field(default_factory=list)
    test_names: list[str] = field(default_factory=list)


def _test_names(tree: ast.Module) -> list[str]:
    names = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test"):
            names.append(node.name)
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            names.extend(
                f"{node.name}.{m.name}"
                for m in node.body
                if isinstance(m, ast.FunctionDef) and m.name.startswith("test")
            )
    return names


def _imported_roots(tree: ast.Module) -> set[str]:
    roots = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            roots.add(node.module.split(".")[0])
    return roots


def validate_test_source(
    source: str, module_name: str, local_modules: set[str] | None = None
) -> ValidationResult:
    """Check that ``source`` parses, has tests, and imports only what exists.

    ``local_modules`` are the other modules present in the workspace (for
    example ``node``). The module under test is always allowed.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return ValidationResult(False, [f"SyntaxError: {exc.msg} (line {exc.lineno})"])

    errors = []
    names = _test_names(tree)
    if not names:
        errors.append("no test functions found (names must start with 'test')")

    allowed = {module_name, *(local_modules or set())}
    roots = _imported_roots(tree)
    if module_name not in roots:
        errors.append(f"the module under test `{module_name}` is never imported")
    for root in sorted(roots - allowed - SANDBOX_PACKAGES):
        if root not in sys.stdlib_module_names:
            errors.append(f"imports `{root}`, which is not available in the sandbox")
    return ValidationResult(not errors, errors, names)
