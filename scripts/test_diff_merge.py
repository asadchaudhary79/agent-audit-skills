#!/usr/bin/env python3
"""Self-test for audit_diff.py and findings_convert.py --merge (CI, no agent)."""
from __future__ import annotations

import json
import os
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
    with tempfile.TemporaryDirectory() as d:
        repo = Path(d)
        (repo / "route.ts").write_bytes(b"export function GET() {}\n")
        (repo / "middleware.ts").write_bytes(b"requireAdmin();\n")
        (repo / ".env").write_text("X=1\n")
        dirs = [repo / "docs" / "audit" / n for n in ("1", "2", "3")]
        for x in dirs:
            x.mkdir(parents=True)

        def rej(title, control):
            return {"title": title, "area": "SEC", "locations": [{"path": "route.ts", "line": 1}],
                    "reason": "admin role enforced", "controls": [{"path": control}]}

        def run(script, *a):
            return subprocess.run([sys.executable, str(S / script), *map(str, a), "--root", str(repo)],
                                  capture_output=True, text=True, encoding="utf-8",
                                  env={**os.environ, "PYTHONIOENCODING": "utf-8"})

        def read(x):
            return json.loads((x / "findings.json").read_text(encoding="utf-8"))

        first = doc("aaa", [])
        first["rejected"] = [rej("No auth on admin route", "middleware.ts"), rej("Env based", ".env")]
        (dirs[0] / "findings.json").write_text(json.dumps(first))
        checks["rejected: convert accepts the list"] = run("findings_convert.py", dirs[0]).returncode == 0
        stamped = read(dirs[0])["rejected"]
        checks["rejected: hashes stored, never for env files"] = (
            set(stamped[0]["code_hashes"]) == {"route.ts", "middleware.ts"} and ".env" not in stamped[1]["code_hashes"])
        (repo / "middleware.ts").write_bytes(b"requireAdmin();\r\n")
        out = run("audit_diff.py", "--changed-since", dirs[0]).stdout
        checks["rejected: unchanged code still holds (CRLF ignored)"] = "= No auth on admin route" in out
        checks["rejected: unhashable control is rechecked"] = "? Env based" in out
        for x in dirs[1:]:
            (x / "findings.json").write_text(json.dumps(doc("bbb", [])))
        run("audit_diff.py", dirs[0], dirs[1])
        checks["rejected: carried into the next audit"] = [r["title"] for r in read(dirs[1])["rejected"]] == ["No auth on admin route"]
        run("audit_diff.py", dirs[0], dirs[1])
        checks["rejected: carried once"] = len(read(dirs[1])["rejected"]) == 1
        (repo / "middleware.ts").write_text("// check removed\n")
        run("findings_convert.py", dirs[1])
        out = run("audit_diff.py", "--changed-since", dirs[1]).stdout
        checks["rejected: control changed means recheck"] = "? No auth on admin route" in out and "[changed: middleware.ts]" in out
        run("audit_diff.py", dirs[1], dirs[2])
        checks["rejected: changed control is not carried over"] = "rejected" not in read(dirs[2])
        bad = doc("x", [])
        bad["rejected"] = [{**rej("t", "../outside"), "reason": ""}]
        errs = fc.validate(bad)
        checks["rejected: missing reason and outside path refused"] = len(errs) == 2
        m = repo / "merge"
        m.mkdir()
        a, b = doc("c", [f("SEC-001", "Reported issue", "high", "route.ts")]), doc("c", [])
        b["rejected"] = [rej("Reported issue", "middleware.ts"), rej("Other", "middleware.ts")]
        (m / "findings.a.json").write_text(json.dumps(a))
        (m / "findings.b.json").write_text(json.dumps(b))
        run("findings_convert.py", m, "--merge")
        checks["rejected: merged, but a reported finding wins"] = [r["title"] for r in read(m)["rejected"]] == ["Other"]
    for use_git in (True, False):
        tag = "callers (git)" if use_git else "callers (no git)"
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            if use_git:
                subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            (repo / "users.ts").write_text("export function deleteUser() {}\n")
            (repo / "admin.ts").write_text("requireAdmin(); deleteUser();\n")
            (repo / "other.ts").write_text("deleteUserLater();\n")
            a, b = repo / "docs" / "audit" / "1", repo / "docs" / "audit" / "2"
            a.mkdir(parents=True); b.mkdir()
            first = doc("aaa", [])
            first["rejected"] = [{"title": "deleteUser has no role check", "area": "SEC",
                                  "locations": [{"path": "users.ts"}], "reason": "only the admin route calls it",
                                  "controls": [{"path": "admin.ts"}], "callers_of": ["deleteUser"]}]
            (a / "findings.json").write_text(json.dumps(first))
            (b / "findings.json").write_text(json.dumps(doc("bbb", [])))

            def run(script, *args):
                return subprocess.run([sys.executable, str(S / script), *map(str, args), "--root", str(repo)],
                                      capture_output=True, text=True, encoding="utf-8",
                                      env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout

            run("findings_convert.py", a)
            saved = json.loads((a / "findings.json").read_text(encoding="utf-8"))["rejected"][0]["callers"]
            checks[f"{tag}: whole-word callers recorded, reports ignored"] = set(saved["deleteUser"]) == {"users.ts", "admin.ts"}
            checks[f"{tag}: holds while nothing changed"] = "= deleteUser" in run("audit_diff.py", "--changed-since", a)
            (repo / "new-route.ts").write_text("deleteUser();\n")
            run("findings_convert.py", a)
            out = run("audit_diff.py", "--changed-since", a)
            checks[f"{tag}: new unguarded file means recheck"] = "? deleteUser" in out and "new caller of deleteUser: new-route.ts" in out
            run("audit_diff.py", a, b)
            checks[f"{tag}: not carried over"] = "rejected" not in json.loads((b / "findings.json").read_text(encoding="utf-8"))
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
