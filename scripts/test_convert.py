#!/usr/bin/env python3
"""Self-test for shared/scripts/findings_convert.py (runs in CI, no agent needed)."""
from __future__ import annotations

import csv
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared" / "scripts"))
import findings_convert as fc  # noqa: E402

DOC = {
    "schema_version": "1.0",
    "project": {"name": "demo", "commit": "abc1234"},
    "generated_at": "2026-12-21T10:00:00+00:00",
    "findings": [
        {"id": "SEC-001", "title": "Order API returns any user's order (IDOR)", "severity": "high",
         "confidence": "confirmed-code", "area": "SEC", "effort": "S", "status": "open",
         "locations": [{"path": "app/api/orders/[id]/route.ts", "line": 9, "symbol": "GET /api/orders/[id]"}],
         "standards": {"cwe": ["CWE-639"], "owasp_top10_2025": ["A01:2025"]},
         "description": "Signed-in users can read any order. <script>alert(1)</script>",
         "fix_example": {"language": "ts", "before": "query(\"SELECT * FROM orders WHERE id = $1\", [id])",
                         "after": "query(\"SELECT * FROM orders WHERE id = $1 AND user_id = $2\", [id, userId])",
                         "why": "Only the owner's row matches."},
         "guidance": {"do": ["Scope queries by the session user"], "dont": ["Trust ids from the URL"]},
         "verify_fix": "User B requests user A's order and gets 404."},
        {"id": "TEST-001", "title": "No automated tests", "severity": "low", "confidence": "confirmed-code",
         "area": "TEST", "status": "open", "locations": []},
        {"id": "PAY-001", "title": "Fixed already", "severity": "critical", "confidence": "confirmed-code",
         "area": "PAY", "status": "fixed", "locations": [{"path": "a.ts", "line": 1}]},
    ],
}


def main() -> int:
    checks = {}
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        (out / "findings.json").write_text(json.dumps(DOC), encoding="utf-8")
        checks["valid document passes"] = fc.validate(DOC) == []
        bad = json.loads(json.dumps(DOC))
        bad["findings"][0]["severity"] = "severe"
        bad["findings"][1]["id"] = "SEC-001"
        bad["findings"][2]["locations"] = [{"path": "/abs/path.ts"}]
        errs = fc.validate(bad)
        checks["invalid severity, duplicate id and absolute path rejected"] = len(errs) == 3
        sys.argv = ["x", str(out)]
        checks["convert exits 0"] = fc.main() == 0
        rows = list(csv.DictReader((out / "findings.csv").open(encoding="utf-8")))
        checks["csv has all findings"] = [r["id"] for r in rows] == ["SEC-001", "TEST-001", "PAY-001"]
        checks["csv location format"] = rows[0]["location"] == "app/api/orders/[id]/route.ts:9 (GET /api/orders/[id])"
        sarif = json.loads((out / "findings.sarif").read_text(encoding="utf-8"))
        res = sarif["runs"][0]["results"]
        checks["sarif 2.1.0"] = sarif["version"] == "2.1.0"
        checks["sarif skips fixed and project-wide"] = [r["ruleId"] for r in res] == ["SEC-001"]
        checks["sarif cwe tag"] = "external/cwe/cwe-639" in sarif["runs"][0]["tool"]["driver"]["rules"][0]["properties"]["tags"]
        rule = sarif["runs"][0]["tool"]["driver"]["rules"][0]
        checks["sarif help shows current and fixed code"] = all(x in rule["help"]["markdown"] for x in (
            "**Current code**", "**Fixed code**", "AND user_id = $2", "**Don't**", "**How to verify the fix.**"))
        page = (out / "findings.html").read_text(encoding="utf-8")
        checks["html report written with every finding"] = all(i in page for i in ("SEC-001", "TEST-001", "PAY-001"))
        checks["html shows fix code, rules and verify"] = all(x in page for x in (
            "Fixed code", "AND user_id = $2", "Scope queries by the session user", "How to verify the fix"))
        checks["html escapes finding text"] = "<script>alert(1)" not in page and "&lt;script&gt;alert(1)" in page
        checks["html loads nothing from the network"] = "default-src 'none'" in page and "http://" not in page.split("<footer>")[0]
        bad2 = json.loads(json.dumps(DOC))
        bad2["findings"][0]["fix_example"] = {"before": "x"}
        bad2["findings"][0]["guidance"] = {"do": "not a list"}
        checks["fix_example without 'after' and non-list guidance rejected"] = len(fc.validate(bad2)) == 2
        checks["code fence outgrows backticks inside the code"] = fc.fence("a ``` b").startswith("````")
        doc2 = json.loads((out / "findings.json").read_text(encoding="utf-8"))
        checks["fingerprints added"] = all(f.get("fingerprint") for f in doc2["findings"])
        moved = json.loads(json.dumps(DOC["findings"][0]))
        moved["locations"][0]["line"] = 42
        checks["fingerprint ignores line moves"] = fc.fingerprint(moved) == fc.fingerprint(DOC["findings"][0])
        (out / "findings.json").unlink()
        sys.argv = ["x", str(out), "--from-csv"]
        fc.main()
        back = json.loads((out / "findings.json").read_text(encoding="utf-8"))
        checks["csv round-trip"] = fc.validate(back) == [] and back["findings"][0]["locations"][0]["line"] == 9
    with tempfile.TemporaryDirectory() as d:
        new_areas = {"API": "security", "THR": "security", "TEN": "security", "AGT": "security", "A11Y": "a11y", "AI": "security"}
        doc = {**DOC, "findings": [
            {"id": f"{a}-001", "title": f"{a} finding", "severity": "medium", "confidence": "confirmed-code", "area": a,
             "status": "open", "locations": [{"path": f"src/{a.lower()}.ts", "line": 3}]} for a in new_areas]}
        checks["new areas API/THR/TEN/AGT/A11Y/AI validate"] = fc.validate(doc) == []
        fc.to_sarif(doc, Path(d) / "n.sarif")
        rules = json.loads((Path(d) / "n.sarif").read_text())["runs"][0]["tool"]["driver"]["rules"]
        checks["new areas get the right SARIF tag"] = all(
            new_areas[r["id"].split("-")[0]] in r["properties"]["tags"] for r in rules) and len(rules) == 6
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        doc = json.loads(json.dumps(DOC))
        for f in doc["findings"]:
            f["fingerprint"] = fc.fingerprint(f)
        (root / ".audit-ignore.yml").write_text(
            f"- fingerprint: {doc['findings'][0]['fingerprint']}  # IDOR accepted\n"
            "  reason: Orders are public in this demo\n  owner: team\n  expires: 2099-01-01\n"
            "- id: TEST-001\n  reason: tests live in another repo\n  expires: 2020-01-01\n"
            "- id: PAY-001\n  owner: nobody\n", encoding="utf-8")
        doc["findings"][1]["status"] = "accepted-risk"
        notes = fc.apply_ignores(doc, root, today="2026-12-21")
        checks["accepted risk applied by fingerprint"] = (doc["findings"][0]["status"] == "accepted-risk"
                                                          and doc["findings"][0]["suppressed"]["owner"] == "team")
        checks["expired acceptance re-opens the finding"] = doc["findings"][1]["status"] == "open"
        checks["entry without a reason is not applied"] = doc["findings"][2]["status"] == "fixed" and any("no reason" in n for n in notes)
        doc["findings"][2]["status"] = "accepted-risk"  # set by an auditor, not by an ignore file
        cleared = fc.reset_suppressed(doc)
        checks["reset-suppressed reopens only ignore-file suppressions"] = (
            len(cleared) == 1 and doc["findings"][0]["status"] == "open" and "suppressed" not in doc["findings"][0]
            and doc["findings"][2]["status"] == "accepted-risk")
        doc["findings"][2]["status"] = "fixed"
        fc.apply_ignores(doc, root, today="2026-12-21")
        out = root / "o"
        out.mkdir()
        checks["accepted risks are left out of SARIF"] = fc.to_sarif(doc, out / "s.sarif") >= 0 and not json.loads(
            (out / "s.sarif").read_text())["runs"][0]["results"]
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
