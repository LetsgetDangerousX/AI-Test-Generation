# Experiment Design

> Status: **planned methodology.** No experiments have been run and no results
> exist. This document records the planned design only. It contains no
> findings or conclusions.

## Research question

> Does iterative AI-driven test generation improve test validity, code coverage,
> and bug detection compared with one-shot LLM test generation and traditional
> baseline testing?

## Approaches compared

| ID           | Approach                                    | Description |
| ------------ | ------------------------------------------- | ----------- |
| Baseline A   | Manually written tests                      | Hand-written pytest suites stored in `benchmarks/manual_tests/`, written before generated tests are inspected. |
| Baseline B   | One-shot LLM generation                     | A single generation request per function, with no execution feedback. |
| Experimental | Iterative LLM generation with feedback      | Generate, execute against the correct implementation, revise using failure feedback, and repeat up to *N* attempts. |

Baseline B and the Experimental approach use the **same model, prompt template,
and sampling settings** for the first attempt. The only difference is the
feedback loop.

## Benchmark subjects

- **Correct implementations** (`benchmarks/correct/`): a set of small to medium
  Python functions or modules with clear specifications, covering varied
  constructs such as branching, loops, string and number handling, data
  structures, and error handling.
- **Buggy implementations** (`benchmarks/buggy/`): for each correct
  implementation, one or more variants, each containing a single intentional
  defect (for example, off-by-one errors, wrong comparison operators, missing
  edge-case handling, or an incorrect exception). Each bug should be documented
  with its type and location.
- Buggy variants keep the same public interface as their correct counterparts,
  so the same tests can run against both.
- Benchmark files are frozen once experiments begin.

## Measurements

### Test validity

- A generated test is **valid** if it parses, is collected by pytest, and
  **passes on the correct implementation**.
- Report the valid tests as a fraction of all generated tests, per function and
  overall. Also report the breakdown of invalid tests: syntax error, import
  error, runtime error, assertion failure on correct code, and timeout.

### Code coverage

- Statement and branch coverage of the **correct** implementation, measured with
  coverage.py (via pytest-cov) inside the isolated runner.
- Coverage is computed using **valid tests only**, so failing tests do not
  inflate it.

### Bug detection

- A buggy variant is **detected** if at least one valid test (as judged on the
  correct implementation) fails on that variant.
- Bug detection rate = detected variants / total variants, per approach.
  It can also be broken down by bug type.

### Secondary measurements (optional)

- Number of iterations used, LLM calls and tokens, wall-clock time.

## Procedure (planned)

1. Freeze the benchmark suite and the manual tests.
2. For each function, produce a test suite with each approach.
3. Run every suite in the isolated runner against the correct implementation,
   then against each buggy variant.
4. Compute the metrics with the shared metrics code.
5. Repeat the LLM-based approaches over several seeds or runs to estimate
   variance.

## Reproducibility considerations

- Record the model identifier and version, prompt templates (versioned in the
  repo), temperature and other sampling parameters, random seed, maximum
  revision attempts, timeout, and dependency versions for every run.
- LLM output is non-deterministic even with fixed settings. Use multiple runs
  and report spread as well as central tendency.
- Store raw LLM responses and run records, not only aggregates, so metrics can
  be recomputed without new LLM calls.
- Use one execution environment (container image) for all approaches.
- Feedback in the iterative approach comes only from the correct
  implementation. Buggy variants are never shown to the generator.

## Potential threats to validity

- **Internal validity**
  - *Bug leakage:* if feedback or prompts expose buggy behaviour, detection rates
    will be inflated. This is mitigated by giving feedback from correct code
    only.
  - *Manual test bias:* manual tests written by the people who also wrote the
    bugs may target those bugs. This is mitigated by writing manual tests from
    specifications, ideally before or separately from bug injection.
  - *Implementation errors* in the harness or metrics. This is mitigated by unit
    tests for the evaluation code.
- **Construct validity**
  - Coverage and mutation-style bug detection are proxies for real test quality.
  - Our definition of "valid" (passes on correct code) can count weak tests,
    such as tests with trivial assertions, as valid.
- **External validity**
  - Small benchmark functions may not represent real-world code.
  - Injected bugs may not reflect the distribution of real defects.
  - Results may be specific to the chosen LLM and prompt.
  - *Data contamination:* well-known functions may appear in the LLM's training
    data.
- **Conclusion validity**
  - A small benchmark and few runs limit statistical power. Report this, and use
    appropriate tests or confidence intervals.
- **Fairness of comparison**
  - The iterative approach uses more LLM calls than one-shot generation. Report
    cost alongside quality.

## Report structure (for reference)

The final report (at least four pages) will contain: Abstract, Introduction,
Related Work, Method, Results, Discussion, Conclusion, and Future Work. Under
course rules **the report is written by the group members without AI
assistance.** This document is planning material only.
