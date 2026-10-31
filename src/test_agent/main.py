"""Command-line entry point for the test generation agent.

Future responsibilities:
    * Parse command-line arguments (target source file, approach, output path).
    * Load settings via ``test_agent.config.settings``.
    * Run the pipeline: analyze -> generate -> execute -> refine -> measure.

Currently this only reports that the pipeline is not yet implemented.
"""

from test_agent import __version__


def main() -> int:
    """Run the CLI. Returns a process exit code."""
    print(f"test-agent {__version__}: scaffold only; the pipeline is not implemented.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
