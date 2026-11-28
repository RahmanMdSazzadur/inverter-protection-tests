"""Shared fixtures and a traceability report.

Every test is tagged with @pytest.mark.req("REQ-xx"). After the run, a
requirement -> test -> result table is written to reports/traceability.md.
"""

import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pytest

from inverter_sim import Inverter

REQ_FILE = Path(__file__).resolve().parents[1] / "requirements.md"
REPORT = Path(__file__).resolve().parents[1] / "reports" / "traceability.md"

_results: dict[str, list[tuple[str, str]]] = defaultdict(list)


def pytest_configure(config):
    config.addinivalue_line("markers", "req(id): requirement covered by the test")


@pytest.fixture
def inv():
    """A fresh inverter in STANDBY with nominal conditions."""
    return Inverter()


@pytest.fixture
def running(inv):
    """A fresh inverter already RUNNING at 700 V, 25 °C."""
    assert inv.start()
    return inv


def run_cycles(inverter, n, voltage, temp=25.0):
    """Apply the same measurements for n control cycles (n ms)."""
    for _ in range(n):
        inverter.step(voltage, temp)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" and not (report.when == "setup" and report.failed):
        return
    for mark in item.iter_markers("req"):
        _results[mark.args[0]].append((item.name, report.outcome.upper()))


def pytest_sessionfinish(session, exitstatus):
    req_ids = re.findall(r"^\| (REQ-\d+) \|", REQ_FILE.read_text(), re.M)
    lines = [
        "# Traceability report",
        "",
        f"Generated {datetime.now():%Y-%m-%d %H:%M} by `pytest`.",
        "",
        "| Requirement | Tests | Result |",
        "| --- | --- | --- |",
    ]
    uncovered = []
    for rid in req_ids:
        tests = _results.get(rid, [])
        if not tests:
            uncovered.append(rid)
            lines.append(f"| {rid} | — | NOT COVERED |")
            continue
        names = "<br>".join(t for t, _ in tests)
        status = "PASS" if all(r == "PASSED" for _, r in tests) else "FAIL"
        lines.append(f"| {rid} | {names} | {status} ({len(tests)} tests) |")
    lines += ["", f"Requirements: {len(req_ids)}, not covered: {len(uncovered)}"]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n")
