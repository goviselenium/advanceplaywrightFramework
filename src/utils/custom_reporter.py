"""Simplified TTA HTML reporter as a pytest plugin."""

from __future__ import annotations

import html
import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pytest


@dataclass
class TestRecord:
  nodeid: str
  outcome: str
  duration: float
  longrepr: str = ""


class TTAReporter:
  def __init__(self) -> None:
    self.records: list[TestRecord] = []
    self.started = datetime.now()
    self.output_dir = Path("tta-report")
    self.output_dir.mkdir(exist_ok=True)
    run_id = self.started.strftime("%Y%m%d_%H%M%S")
    self.output_file = self.output_dir / f"report_{run_id}.html"

  def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
    if report.when != "call":
      return
    longrepr = ""
    if report.longrepr:
      longrepr = str(report.longrepr)
    self.records.append(
      TestRecord(
        nodeid=report.nodeid,
        outcome=report.outcome,
        duration=getattr(report, "duration", 0.0) or 0.0,
        longrepr=longrepr,
      )
    )

  def pytest_sessionfinish(self, session: pytest.Session) -> None:
    ended = datetime.now()
    passed = sum(1 for r in self.records if r.outcome == "passed")
    failed = sum(1 for r in self.records if r.outcome == "failed")
    skipped = sum(1 for r in self.records if r.outcome == "skipped")
    total = len(self.records)

    rows = []
    for rec in self.records:
      status_class = rec.outcome
      rows.append(
        f"<tr class='{status_class}'>"
        f"<td>{html.escape(rec.nodeid)}</td>"
        f"<td>{html.escape(rec.outcome)}</td>"
        f"<td>{rec.duration:.2f}s</td>"
        f"<td><pre>{html.escape(rec.longrepr)}</pre></td>"
        f"</tr>"
      )

    env = os.getenv("TTA_ENV", "qa")
    content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>TTA Playwright Report</title>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 2rem;
           background: #0f172a; color: #e2e8f0; }}
    h1 {{ color: #38bdf8; }}
    .summary span {{ margin-right: 1rem; padding: .25rem .75rem; border-radius: 4px; }}
    .passed {{ background: #14532d; }}
    .failed {{ background: #7f1d1d; }}
    .skipped {{ background: #713f12; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 1.5rem; }}
    th, td {{ border: 1px solid #334155; padding: .5rem; text-align: left; vertical-align: top; }}
    th {{ background: #1e293b; }}
    tr.failed td {{ background: #450a0a; }}
    tr.passed td {{ background: #052e16; }}
    pre {{ white-space: pre-wrap; font-size: .85rem; }}
  </style>
</head>
<body>
  <h1>TTA Playwright Automation Report</h1>
  <p>Environment: {html.escape(env)} | Started: {self.started} | Ended: {ended}</p>
  <div class="summary">
    <span class="passed">Passed: {passed}</span>
    <span class="failed">Failed: {failed}</span>
    <span class="skipped">Skipped: {skipped}</span>
    <span>Total: {total}</span>
  </div>
  <table>
    <thead><tr><th>Test</th><th>Status</th><th>Duration</th><th>Details</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
</body>
</html>"""
    self.output_file.write_text(content, encoding="utf-8")
    print(f"\n📡 TTA report: {self.output_file}")

    results_path = Path("test-results")
    results_path.mkdir(exist_ok=True)
    (results_path / "results.json").write_text(
      json.dumps(
        {
          "started": self.started.isoformat(),
          "ended": ended.isoformat(),
          "stats": {"passed": passed, "failed": failed, "skipped": skipped, "total": total},
          "tests": [rec.__dict__ for rec in self.records],
        },
        indent=2,
      ),
      encoding="utf-8",
    )


def pytest_configure(config: pytest.Config) -> None:
  if not hasattr(config, "_tta_reporter"):
    config._tta_reporter = TTAReporter()  # type: ignore[attr-defined]
    config.pluginmanager.register(config._tta_reporter, "tta_reporter")  # type: ignore[attr-defined]
