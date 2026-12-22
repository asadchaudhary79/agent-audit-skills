#!/usr/bin/env python3
"""Self-test for audit_gate.py: thresholds, baseline matching, accepted risks, exit codes (CI, no agent)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / "shared" / "scripts" / "audit_gate.py"


def f(fid, title, sev, path, status="open", symbol=None, line=1):
    loc = {"path": path, "line": line}
    if symbol:
        loc["symbol"] = symbol
    return {"id": fid, "title": title, "severity": sev, "confidence": "confirmed-code", "area": fid.split("-")[0],
            "status": status, "locations": [loc]}


def write(d: Path, findings) -> None:
    d.mkdir(exist_ok=True)
    (d / "findings.json").write_text(json.dumps({"schema_version": "1.0", "project": {"name": "t"},
                                                 "generated_at": "x", "findings": findings}), encoding="utf-8")


def run(*args) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(GATE), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8")


def main() -> int:
    checks = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        old, new = tmp / "old", tmp / "new"
        write(old, [f("SEC-001", "IDOR on orders", "high", "a.ts", symbol="GET /api/orders/[id]"),
                    f("SEC-002", "Missing CSP header", "low", "next.config.js")])
        base = tmp / ".audit-baseline.json"
        r = run(old, "--write-baseline", base)
        checks["baseline written with both open findings"] = r.returncode == 0 and len(
            json.loads(base.read_text(encoding="utf-8"))["findings"]) == 2

        write(new, [
            # same issue, reworded title and moved line: matches the baseline by area + path + symbol
            f("SEC-001", "Order lookup lacks an ownership check", "high", "a.ts", symbol="GET /api/orders/[id]", line=40),
            f("SEC-002", "Missing CSP header", "low", "next.config.js"),
            {**f("SEC-003", "SQL injection in search | <b>x</b>", "critical", "e.ts"),
             "description": "The search term is concatenated into SQL.",
             "fix_example": {"language": "ts", "before": "query(`SELECT * FROM p WHERE name LIKE '%${q}%'`)",
                             "after": "query(\"SELECT * FROM p WHERE name ILIKE $1\", [`%${q}%`])"},
             "guidance": {"dont": ["Build SQL with string templates"]}, "verify_fix": "Search for a quote and get 200."},
            f("SEC-004", "Verbose error messages", "medium", "f.ts"),
            f("SEC-005", "Weak secret fallback", "high", "c.ts", status="accepted-risk"),
            f("SEC-006", "Open redirect", "high", "g.ts", status="fixed"),
        ])
        summary = tmp / "summary.md"
        r = run(new, "--baseline", base, "--fail-on", "high", "--summary", summary)
        checks["new critical fails the gate (exit 1)"] = r.returncode == 1
        text = summary.read_text(encoding="utf-8") if summary.exists() else ""
        checks["summary lists the new critical"] = "SEC-003" in text and "1 new finding" in text
        checks["reworded known finding matched by symbol, not reported"] = "SEC-001" not in text
        checks["accepted risk and fixed findings do not block"] = "SEC-005" not in text and "SEC-006" not in text
        checks["new medium shown below threshold"] = "SEC-004" in text and "Known (baseline): **2**" in text
        checks["blocking finding gets a fix section with current and fixed code"] = all(x in text for x in (
            "How to fix the blocking findings", "<details>", "**Current code**", "**Fixed code**", "ILIKE $1",
            "**Don't:** Build SQL with string templates", "findings.html"))
        checks["fix section only for blocking findings"] = text.count("<details>") == 1
        checks["severity icons match findings.html (🔴 Critical, 🟠 Medium)"] = (
            "🔴 Critical" in text and "🟠 Medium" in text and "🟡 Medium" not in text)
        checks["untrusted title is escaped"] = "\\|" in text and "<b>" not in text

        r = run(new, "--baseline", base, "--fail-on", "critical")
        checks["fail-on critical still fails on the critical"] = r.returncode == 1
        write(new, [f("SEC-001", "IDOR on orders", "high", "a.ts", symbol="GET /api/orders/[id]"),
                    f("SEC-004", "Verbose error messages", "medium", "f.ts")])
        checks["only known + below-threshold findings pass (exit 0)"] = run(new, "--baseline", base).returncode == 0
        checks["fail-on none never fails"] = run(new, "--fail-on", "none").returncode == 0
        checks["no baseline: known high now blocks"] = run(new).returncode == 1
        checks["fail-on medium blocks the new medium"] = run(new, "--baseline", base, "--fail-on", "medium").returncode == 1
        checks["bad --fail-on value exits 2"] = run(new, "--fail-on", "severe").returncode == 2
        (new / "findings.json").write_text("{not json", encoding="utf-8")
        checks["invalid findings.json exits 2"] = run(new).returncode == 2
        checks["missing findings.json exits 2"] = run(tmp / "nowhere").returncode == 2
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
