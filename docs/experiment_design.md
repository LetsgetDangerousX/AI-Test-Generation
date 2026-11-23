# Experiment Design

> Status: **implemented methodology.** This document records the design. It
> contains no findings or conclusions; results live in `results/`.

## Research question

> Does iterative AI-driven test generation improve test validity, code coverage,
> and bug detection compared with one-shot LLM test generation and traditional
> baseline testing?

## Approaches compared

| ID           | Approach                               | Description |
| ------------ | -------------------------------------- | ----------- |
| Baseline A   | Manually written tests                 | The QuixBugs pytest suites (`benchmarks/manual_tests/`), with only their imports adapted. |
| Baseline B   | One-shot LLM generation                | Attempt 0 of each LLM run: one request, no execution feedback. |
| Experimental | Iterative LLM generation with feedback | The last attempt of the same run: generate, run on the correct program, revise from the feedback, up to *N* = `max_revision_attempts` revisions (default 3). |

Baseline B and the Experimental approach come from the **same run**: attempt 0
is literally the one-shot suite, so they share the model, prompt, and first
sample, and the comparison is paired per (program, repetition). The only
difference is the feedback loop. The model is `claude-sonnet-5-5` by default,
called through the Claude Code CLI, which exposes no temperature or seed;
repetitions (default 3) estimate the variance.

What the LLM sees: the correct program's code (module-level string literals
removed, original line numbers kept), the QuixBugs specification text, the
AST analysis summary, and helper modules (`node.py`) where needed. It never
sees the buggy program or its results.

## Benchmark subjects

- **QuixBugs** (Lin et al., 2017; commit recorded in `benchmarks/manifest.json`):
  40 small Python programs (sorting, searching, graph algorithms, dynamic
  programming, string and number handling).
- **Correct implementations** (`benchmarks/correct/`) and **buggy
  implementations** (`benchmarks/buggy/`): each buggy program has exactly one
  real defect, from the QuixBugs authors. Both are copied verbatim by
  `scripts/import_quixbugs.py`.
- Six graph programs use `benchmarks/support/node.py`.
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

### Mutation score

- QuixBugs has one bug per program, and a strong suite detects most of them,
  so detection alone can hit a ceiling. Mutation analysis adds a finer
  measure.
- Mutants are generated from the correct program by `test_agent.mutation`:
  arithmetic, relational, and logical operator replacement, `not` deletion,
  integer constant + 1, and simple statement deletion, one change per mutant,
  inside function bodies only. Duplicates are removed; at most 30 per program
  are kept, sampled with the fixed seed, so every approach faces the same set
  (552 mutants before the cap, 541 after; every program has at least 2).
- A mutant is **killed** if at least one valid test does not pass on it
  (fails, errors, times out, or crashes). Mutation score = killed / mutants.
- **Relative mutation score:** killed / mutants killed by any suite in the run
  for that program. This removes mutants no suite kills (likely equivalent
  mutants) from the denominator.
- Mutants run for the manual suite and for the one-shot and final iterative
  suites (not for intermediate attempts).

### Secondary measurements (optional)

- Number of iterations used, LLM calls and tokens, wall-clock time.

## Procedure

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
  - *Manual test bias:* the QuixBugs tests were written by the authors who
    collected the bugs, to expose them. They are a strong reference point, not
    a neutral baseline; their bug detection is expected to be near 100% by
    construction.
  - *Implementation errors* in the harness or metrics. This is mitigated by unit
    tests for the evaluation code.
- **Construct validity**
  - Coverage, bug detection, and mutation score are proxies for real test
    quality. Some mutants are equivalent to the original program and can never
    be killed; the relative mutation score reduces, but does not remove, this
    effect.
  - Our definition of "valid" (passes on correct code) can count weak tests,
    such as tests with trivial assertions, as valid.
- **External validity**
  - Small benchmark functions may not represent real-world code.
  - Injected bugs may not reflect the distribution of real defects.
  - Results may be specific to the chosen LLM and prompt.
  - *Data contamination:* QuixBugs is public and well known, so the model may
    have seen these programs, their bugs, and their tests during training.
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
