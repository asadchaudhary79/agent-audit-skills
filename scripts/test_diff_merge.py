#!/usr/bin/env python3
"""Self-test for audit_diff.py and findings_convert.py --merge (CI, no agent)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "shared" / "scripts"
sys.path.insert(0, str(S))
import findings_convert as fc  # noqa: E402


def f(fid, title, sev, path, status="open"):
    return {"id": fid, "title": title, "severity": sev, "confidence": "confirmed-code", "area": fid.split("-")[0],
            "status": status, "locations": [{"path": path, "line": 1}]}


def doc(commit, findings):
    return {"schema_version": "1.0", "project": {"name": "t", "commit": commit}, "generated_at": "x", "findings": findings}


def main() -> int:
    checks = {}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        old, new = d / "old", d / "new"
        old.mkdir(); new.mkdir()
        (old / "findings.json").write_text(json.dumps(doc("aaa", [
            f("SEC-001", "IDOR on orders", "high", "a.ts"),
            f("SEC-002", "Open redirect in callback", "medium", "b.ts"),
            f("SEC-003", "Weak secret fallback", "high", "c.ts", "fixed"),
            f("SEC-004", "Missing CSP header", "low", "d.ts")])))
        (new / "findings.json").write_text(json.dumps(doc("bbb", [
            f("SEC-001", "IDOR on orders", "high", "a.ts"),
            f("SEC-003", "Weak secret fallback", "high", "c.ts"),
            f("SEC-005", "SQL injection in search", "critical", "e.ts"),
            f("SEC-004", "Missing CSP header", "low", "d.ts", "accepted-risk")])))
        subprocess.run([sys.executable, str(S / "audit_diff.py"), str(old), str(new)], check=True, capture_output=True)
        res = json.loads((new / "audit-diff.json").read_text())
        ids = {k: sorted(i["id"] for i in v) for k, v in res["items"].items()}
        checks["fixed detected (removed open finding)"] = ids["fixed"] == ["SEC-002"]
        checks["still open detected"] = ids["still_open"] == ["SEC-001"]
        checks["new detected"] = ids["new"] == ["SEC-005"]
        checks["regressed detected"] = ids["regressed"] == ["SEC-003"]
        checks["accepted detected"] = ids["accepted"] == ["SEC-004"]
        checks["markdown written"] = "Regressed" in (new / "audit-diff.md").read_text()

        out = d / "merge"
        out.mkdir()
        (out / "findings.security.json").write_text(json.dumps(doc("ccc", [
            f("SEC-001", "IDOR on orders", "medium", "a.ts"), f("PAY-001", "Random idempotency key", "high", "p.ts")])))
        (out / "findings.payments.json").write_text(json.dumps(doc("ccc", [
            f("PAY-001", "Webhook not verified", "critical", "w.ts"),
            f("SEC-009", "IDOR on orders", "high", "a.ts")])))
        sys.argv = ["x", str(out), "--merge"]
        checks["merge + convert exits 0"] = fc.main() == 0
        merged = json.loads((out / "findings.json").read_text())["findings"]
        by_title = {m["title"]: m for m in merged}
        checks["duplicate merged into one finding"] = sum(m["title"] == "IDOR on orders" for m in merged) == 1
        checks["merged duplicate keeps higher severity"] = by_title["IDOR on orders"]["severity"] == "high"
        pay = sorted(m["id"] for m in merged if m["area"] == "PAY")
        checks["colliding id renumbered (unique PAY ids)"] = pay == ["PAY-001", "PAY-002"]
        checks["partials moved away"] = not list(out.glob("findings.*.json")) and (out / "partials").exists()
        checks["csv and sarif generated"] = (out / "findings.csv").exists() and (out / "findings.sarif").exists()
    with tempfile.TemporaryDirectory() as d:
        repo = Path(d) / "r"
        repo.mkdir()
        (repo / "app.ts").write_text("export const a = 1;\n")
        (repo / "lib.ts").write_text("export const b = 2;\n")
        g = lambda *a: subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True, text=True).stdout
        g("init", "-q"); g("add", "-A"); g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "a")
        commit = g("rev-parse", "--short", "HEAD").strip()
        old = repo / "docs" / "audit" / "old"
        old.mkdir(parents=True)
        (old / "findings.json").write_text(json.dumps(doc(commit, [f("SEC-001", "x", "high", "app.ts"), f("SEC-002", "y", "low", "lib.ts")])))
        (repo / "app.ts").write_text("export const a = 3;\n")
        out = subprocess.run([sys.executable, str(S / "audit_diff.py"), "--changed-since", str(old.relative_to(repo))],
                             cwd=repo, capture_output=True, text=True).stdout
        listed = [l.strip() for l in out.splitlines() if l.startswith("  ") and not l.strip().startswith("SEC")]
        checks["changed-since lists exact changed paths (no report folder)"] = listed == ["app.ts"]
        checks["changed-since flags findings in changed files"] = "SEC-001" in out and "1 other open" in out
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
