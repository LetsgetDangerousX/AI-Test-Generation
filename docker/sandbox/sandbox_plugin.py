"""Pytest plugin loaded inside the sandbox container.

It does two things:
    * keeps only the test node IDs listed in $SANDBOX_SELECT (if set), and
    * appends one JSON line per collection error, per collected test list,
      and per test phase report to $SANDBOX_RESULTS.

Writing line by line means results survive if pytest later crashes or is
killed, for example by the memory limit.
"""

import json
import os

MAX_MESSAGE = 1500


def _write(record):
    path = os.environ.get("SANDBOX_RESULTS")
    if path:
        with open(path, "a") as f:
            f.write(json.dumps(record) + "\n")


def pytest_collection_modifyitems(config, items):
    select_path = os.environ.get("SANDBOX_SELECT")
    if not select_path:
        return
    with open(select_path) as f:
        wanted = set(json.load(f))
    keep = [item for item in items if item.nodeid in wanted]
    drop = [item for item in items if item.nodeid not in wanted]
    if drop:
        config.hook.pytest_deselected(items=drop)
    items[:] = keep


def pytest_collection_finish(session):
    _write({"kind": "collected", "nodeids": [item.nodeid for item in session.items]})


def pytest_collectreport(report):
    if report.failed:
        _write(
            {
                "kind": "collect_error",
                "nodeid": report.nodeid,
                "message": report.longreprtext[-MAX_MESSAGE:],
            }
        )


def pytest_runtest_logreport(report):
    message = report.longreprtext[-MAX_MESSAGE:] if report.failed else ""
    _write(
        {
            "kind": "test",
            "nodeid": report.nodeid,
            "when": report.when,
            "outcome": report.outcome,
            "message": message,
        }
    )
