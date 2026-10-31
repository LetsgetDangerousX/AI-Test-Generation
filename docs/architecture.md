# Architecture

> Status: **planned design.** None of the components below are implemented yet.
> This document describes how they are intended to work and fit together.

## Pipeline

```
┌─────────────┐   ┌──────────────┐   ┌───────────────────┐   ┌────────────────┐
│ Source Code │──►│ AST Analyzer │──►│ LLM Test Generator│──►│ Test Validator │
└─────────────┘   └──────────────┘   └───────────────────┘   └───────┬────────┘
                                              ▲                      │
                                              │ revision request     ▼
                                     ┌────────┴───────┐   ┌──────────────────────┐
                                     │ Feedback Loop  │◄──│ Isolated Test Runner │
                                     └────────┬───────┘   └──────────────────────┘
                                              │ final suite + run records
                                              ▼
                                     ┌───────────────────┐
                                     │ Metrics Collector │
                                     └───────────────────┘
```

## Components

### 1. AST Analyzer (`test_agent.analyzer.code_analyzer`)

- **Input:** path to, or text of, a Python source file.
- **Output:** a structured description of each function and method: name,
  qualified name, parameters (with defaults and annotations), return
  annotation, docstring, and structural hints such as branches, raised
  exceptions, and loops.
- **Constraint:** purely static. It uses `ast.parse` and never imports or
  executes the target code.

### 2. LLM Test Generator (`test_agent.agent.test_generator`)

- **Input:** analyzer output, plus optional feedback from a prior iteration.
- **Output:** pytest test source code, which is untrusted.
- Builds prompts from versioned templates and calls the LLM through a small
  provider interface. That makes the provider configurable and lets tests use a
  deterministic fake.
- Serves both Baseline B (one call) and the Experimental approach (repeated
  calls driven by the feedback loop).

### 3. Test Validator

- A cheap, static check before execution: does the generated code parse, does it
  import only the module under test, `pytest`, and allowed standard-library
  modules, and does it contain at least one test function?
- Rejects obviously invalid output early and produces a diagnosis the feedback
  loop can use. It can live in `agent` or `execution`; this will be decided
  during implementation.
- This is a quality filter, **not** a security boundary. Isolation is provided
  by the runner.

### 4. Isolated Test Runner (`test_agent.execution.test_runner`)

- **Input:** generated test source plus the target implementation (correct or
  buggy).
- **Output:** a structured run result: per-test outcome (pass, fail, error,
  timeout), tracebacks, captured output (truncated), and coverage data.
- **Security model.** Generated tests are untrusted executable code. The
  runner must support:
  - container isolation (for example, a disposable Docker container per run);
  - restricted filesystem access: a temporary workspace containing only the
    target module and the tests;
  - disabled networking;
  - resource limits on CPU, memory, process count, and output size;
  - a wall-clock timeout (`Settings.execution_timeout_seconds`);
  - no access to host credentials: a clean environment with no inherited
    variables, API keys, home directory, or SSH/cloud configuration.
- Runs no code on the host Python process.

### 5. Feedback Loop (`test_agent.agent.feedback_loop`)

- **Input:** run results from the runner.
- Classifies each failure as either:
  - an **invalid test** (syntax or import error, wrong API usage, a wrong
    expected value on the *correct* implementation), which should be revised;
    or
  - a **potential implementation bug**, which should be kept.
- Sends targeted feedback to the generator and repeats up to
  `Settings.max_revision_attempts` times, or stops early when the suite is
  stable.
- Records each iteration (prompt, response, run result) for reproducibility.

### 6. Metrics Collector (`test_agent.evaluation.metrics`)

- **Input:** final test suites and run records for every approach.
- Computes test validity, statement and branch coverage, and bug detection rate,
  then aggregates the results into pandas tables in `results/`.
- Treats all three approaches identically.

## Supporting the three evaluation approaches

| Approach     | How the test suite is produced                      | Shared stages        |
| ------------ | --------------------------------------------------- | -------------------- |
| Baseline A   | Loaded from `benchmarks/manual_tests/`              | Runner, Metrics      |
| Baseline B   | Analyzer → Generator, run once (no feedback)        | Validator, Runner, Metrics |
| Experimental | Analyzer → Generator ⇄ Runner via Feedback Loop     | Validator, Runner, Metrics |

Only the way tests are produced differs. Execution and measurement code is
shared so the comparison is fair.

**Note on feedback and the buggy variants.** During the iterative loop, tests
receive execution feedback from the **correct** implementation only. Buggy
variants are used only for final measurement, so their behaviour never leaks
into test generation.

## Configuration

`test_agent.config.settings.load_settings()` returns an immutable `Settings`
object built from `TEST_AGENT_*` environment variables (optionally from `.env`)
with safe defaults. Components receive settings as arguments rather than
reading the environment themselves.

## Data flow and artifacts

- Intermediate objects are dataclasses that can be serialized to JSON.
- Each experiment run writes raw records (per function, per approach, per
  iteration) and aggregated metrics to `results/`, along with the settings and
  model details used.
