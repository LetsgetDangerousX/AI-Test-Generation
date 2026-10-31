"""CS440 Group 7: AI Test Generation Agent.

An AI agent that analyzes Python source code and generates pytest unit tests,
refining them iteratively using execution feedback.

Subpackages:
    analyzer:   AST-based analysis of Python source code.
    agent:      LLM-backed test generation and the feedback loop.
    execution:  Isolated execution of generated (untrusted) tests.
    evaluation: Validity, coverage, and bug-detection metrics.
    config:     Application and experiment configuration.

Status: scaffold only. No pipeline stage is implemented yet.
"""

__version__ = "0.1.0"
