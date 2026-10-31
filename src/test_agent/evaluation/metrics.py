"""Metrics: measures the quality of test suites for the experiments.

Status: placeholder. Nothing here is implemented yet, and no experimental
results exist.

Future responsibilities:
    * Calculate test validity: the fraction of generated tests that are
      syntactically valid, collectable, and pass on the correct implementation.
    * Calculate statement and branch coverage on the correct implementation.
    * Calculate bug detection rates: the fraction of buggy implementations for
      which at least one valid test fails.
    * Aggregate per-run results into tables (pandas) for analysis.
    * Support comparisons between the three strategies: manual tests
      (Baseline A), one-shot LLM tests (Baseline B), and iterative LLM tests
      with execution feedback (Experimental).
"""
