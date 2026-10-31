# CS440 AI Test Generation Agent

**CS440: Introduction to Artificial Intelligence, Final Project, Group 7**

> **Status: scaffold only.** The repository structure, packaging, tooling, and
> documentation are in place. None of the agent's pipeline stages are
> implemented yet, and no experiments have been run. See
> [Current development status](#current-development-status).

## Project overview

We are building an AI agent that analyzes Python source code and automatically
generates pytest unit tests. Unlike one-shot generation, the agent runs its
generated tests in an isolated environment, reads the results, and revises the
tests over several rounds.

## Research question

> Does iterative AI-driven test generation improve test validity, code coverage,
> and bug detection compared with one-shot LLM test generation and traditional
> baseline testing?

We compare three approaches:

| Approach         | Description                                         |
| ---------------- | --------------------------------------------------- |
| **Baseline A**   | Manually written tests                              |
| **Baseline B**   | One-shot LLM-generated tests                        |
| **Experimental** | Iterative LLM-generated tests with execution feedback |

## Planned features

All features below are **planned** and not yet implemented.

1. Analyze Python functions using Abstract Syntax Trees (AST).
2. Generate pytest test cases using an LLM (provider to be chosen).
3. Execute generated tests in an isolated environment.
4. Analyze test execution results.
5. Iteratively improve generated tests based on execution feedback.
6. Evaluate tests against correct and intentionally buggy implementations.
7. Measure test validity, code coverage, and bug detection rates.

## Architecture overview

```
Source Code → AST Analyzer → LLM Test Generator → Test Validator
            → Isolated Test Runner → Feedback Loop → Metrics Collector
                                          │
                                          └──► (revise tests, up to N attempts)
```

| Package                   | Responsibility                                        |
| ------------------------- | ----------------------------------------------------- |
| `test_agent.analyzer`     | Static AST analysis of the code under test            |
| `test_agent.agent`        | LLM test generation and the execution-feedback loop   |
| `test_agent.execution`    | Sandboxed execution of generated (untrusted) tests    |
| `test_agent.evaluation`   | Validity, coverage, and bug-detection metrics         |
| `test_agent.config`       | Application, execution, and experiment settings       |

Generated tests are treated as **untrusted code** and will only run inside an
isolated sandbox. See [docs/architecture.md](docs/architecture.md).

## Repository structure

```
.
├── src/test_agent/         # Application package (src layout)
│   ├── main.py             # CLI entry point
│   ├── analyzer/           # AST code analyzer
│   ├── agent/              # Test generator and feedback loop
│   ├── execution/          # Isolated test runner
│   ├── evaluation/         # Metrics
│   └── config/             # Settings
├── benchmarks/
│   ├── correct/            # Reference implementations
│   ├── buggy/              # Intentionally buggy variants
│   └── manual_tests/       # Baseline A: hand-written tests
├── tests/                  # Tests for this project's own code
├── experiments/            # Experiment configurations
├── results/                # Experiment outputs (raw and aggregated)
├── scripts/                # Experiment entry points
├── docs/                   # Architecture, experiment design, dev guide
├── pyproject.toml          # Packaging, pytest, coverage, and Ruff config
├── requirements.txt        # Pinned dependency ranges for submission
└── .env.example            # Template for local configuration (no secrets)
```

## Prerequisites

- Python **3.11 or newer** (`python3 --version`)
- `pip` and `git`
- Later, for isolated execution: a container runtime such as Docker (not needed yet)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/sambrossard/CS440-FInal-Project.git
cd CS440-FInal-Project
```

### 2. Create and activate a virtual environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
```

`pip install -e .` installs the `test_agent` package in editable mode so imports
work from anywhere. (Alternatively, `python -m pip install -e ".[dev]"` installs
the package and the development tools in one step.)

### 4. Optional: local configuration

```bash
cp .env.example .env
```

All settings have safe defaults, so no `.env` file or API key is needed today.
**Never commit `.env` or real credentials.**

## Running tests

```bash
python -m pytest
```

With coverage:

```bash
python -m pytest --cov
```

The test suite requires no LLM API key and no network access.

## Running linting

```bash
ruff check .
ruff format --check .
```

To apply fixes automatically: `ruff check --fix .` and `ruff format .`.

## Running the application

```bash
test-agent                                        # or: python -m test_agent.main
python scripts/run_experiment.py --approach iterative
```

Both entry points are placeholders and only report that the pipeline is not
implemented yet.

## Current development status

| Component                         | Status             |
| --------------------------------- | ------------------ |
| Repository structure and tooling  | ✅ Implemented      |
| Configuration loading (`settings`) | ✅ Minimal (defaults + env vars) |
| AST code analyzer                 | ⏳ Planned          |
| LLM test generator                | ⏳ Planned (provider not chosen) |
| Feedback loop                     | ⏳ Planned          |
| Isolated test runner              | ⏳ Planned          |
| Metrics                           | ⏳ Planned          |
| Benchmark suite                   | ⏳ Planned          |
| Experiments and results           | ⏳ Not started      |

The current tests only check that modules import and configuration loads.
They do not show that any pipeline functionality works.

## Planned experimental evaluation

Each approach will be applied to a benchmark set of Python functions. Each
function has a correct implementation and one or more intentionally buggy
variants. For each resulting test suite we plan to measure:

- **Test validity:** the fraction of tests that are well-formed and pass on the
  correct implementation.
- **Code coverage:** statement and branch coverage of the correct implementation.
- **Bug detection:** the fraction of buggy variants detected by at least one
  valid test.

See [docs/experiment_design.md](docs/experiment_design.md) for the full
methodology. No results have been produced yet.

## Documentation

- [docs/architecture.md](docs/architecture.md): component design and data flow
- [docs/experiment_design.md](docs/experiment_design.md): research methodology
- [docs/development_guide.md](docs/development_guide.md): workflow, conventions,
  and submission checklist
- [AGENTS.md](AGENTS.md): instructions for AI coding assistants

## Course deliverables

Runnable source code, this README, `requirements.txt`, the GitHub repository
link, a ZIP archive of the project, a research report (at least four pages),
peer evaluations, and a presentation or video demo.

> **Academic integrity:** AI assistance is permitted for implementation but
> **not** for writing the final research report. The report is written by the
> group members.

## GitHub repository

https://github.com/sambrossard/CS440-FInal-Project
