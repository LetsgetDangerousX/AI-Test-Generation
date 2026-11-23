"""Import the QuixBugs Python programs into ``benchmarks/``.

QuixBugs (Lin et al., 2017; https://github.com/jkoppel/QuixBugs, MIT license)
has 40 small Python programs, each with a correct version and a version with
exactly one bug. Its pytest test cases serve as our manual baseline
(Baseline A).

Usage:
    git clone https://github.com/jkoppel/QuixBugs.git /path/to/QuixBugs
    python scripts/import_quixbugs.py /path/to/QuixBugs

This writes:
    benchmarks/correct/<name>.py      correct program, copied verbatim
    benchmarks/buggy/<name>.py        buggy program, copied verbatim
    benchmarks/support/node.py        the Node class the graph programs use
    benchmarks/manual_tests/          QuixBugs tests, with imports rewritten
    benchmarks/manifest.json          program list, specs, source commit

The program files are copied without changes. Only the manual tests are
modified, and only to import the module under test directly
(``from gcd import gcd``) so the same sandbox can run them against either
version.
"""

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BENCH = REPO_ROOT / "benchmarks"

# The QuixBugs tests choose the version with a pytest flag. We replace this
# block with a direct import of the module under test.
IMPORT_SWITCH = re.compile(
    r"if pytest\.use_correct:\n"
    r"\s+from correct_python_programs\.(\w+) import (\w+)\n"
    r"else:\n"
    r"\s+from python_programs\.\1 import \2\n"
)

LOAD_TESTDATA = '''"""Load QuixBugs JSON test cases stored next to this file."""

import json
from pathlib import Path


def load_json_testcases(algorithm):
    path = Path(__file__).parent / "json_testcases" / f"{algorithm}.json"
    with open(path) as data_file:
        return [json.loads(line) for line in data_file]
'''


def trailing_docstring(source: str) -> str | None:
    """Return the last module-level string literal (the QuixBugs spec)."""
    strings = [
        node.value.value
        for node in ast.parse(source).body
        if isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    ]
    return strings[-1].strip() if strings else None


def convert_manual_test(source: str) -> str:
    """Rewrite one QuixBugs test file to import its module directly."""
    converted, count = IMPORT_SWITCH.subn(r"from \1 import \2\n", source)
    if count != 1:
        raise ValueError("expected exactly one use_correct import block")
    # Keep the QuixBugs default: the one 4-minute knapsack case is skipped.
    return converted.replace("pytest.run_slow", "False")


def program_names(quixbugs: Path) -> list[str]:
    """Names of the programs that have a test file in python_testcases."""
    return sorted(
        p.stem.removeprefix("test_")
        for p in (quixbugs / "python_testcases").glob("test_*.py")
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("quixbugs", type=Path, help="path to a QuixBugs checkout")
    args = parser.parse_args(argv)
    src: Path = args.quixbugs.resolve()

    commit = subprocess.run(
        ["git", "-C", str(src), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    for sub in ("correct", "buggy", "support", "manual_tests"):
        (BENCH / sub).mkdir(parents=True, exist_ok=True)
    (BENCH / "manual_tests" / "json_testcases").mkdir(exist_ok=True)

    shutil.copyfile(src / "python_programs" / "node.py", BENCH / "support" / "node.py")
    (BENCH / "manual_tests" / "load_testdata.py").write_text(LOAD_TESTDATA)

    programs = []
    for name in program_names(src):
        correct = src / "correct_python_programs" / f"{name}.py"
        buggy = src / "python_programs" / f"{name}.py"
        test = src / "python_testcases" / f"test_{name}.py"
        shutil.copyfile(correct, BENCH / "correct" / f"{name}.py")
        shutil.copyfile(buggy, BENCH / "buggy" / f"{name}.py")

        test_source = test.read_text()
        manual_files = [f"test_{name}.py"]
        (BENCH / "manual_tests" / f"test_{name}.py").write_text(
            convert_manual_test(test_source)
        )
        if "load_json_testcases" in test_source:
            json_name = f"json_testcases/{name}.json"
            shutil.copyfile(src / json_name, BENCH / "manual_tests" / json_name)
            manual_files += ["load_testdata.py", json_name]

        programs.append(
            {
                "name": name,
                "needs_node": "from node import Node" in test_source,
                "spec": trailing_docstring(buggy.read_text()),
                "manual_test_files": manual_files,
            }
        )

    manifest = {
        "source": "https://github.com/jkoppel/QuixBugs",
        "commit": commit,
        "license": "MIT",
        "programs": programs,
    }
    (BENCH / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Imported {len(programs)} programs from QuixBugs {commit[:10]}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
