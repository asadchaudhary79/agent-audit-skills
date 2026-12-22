#!/usr/bin/env python3
"""Self-test for issues_export.py: preview files, filters, secret redaction, and --create with a fake
`gh` (no network): labels, duplicate skipping by fingerprint, and the created.json record."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT = ROOT / "shared" / "scripts" / "issues_export.py"

FAKE_GH = r'''
import json, os, sys
log = os.environ["FAKE_GH_LOG"]
calls = json.load(open(log)) if os.path.exists(log) else []
calls.append(sys.argv[1:])
json.dump(calls, open(log, "w"))
a = sys.argv[1:]
if a[:2] == ["issue", "list"]:
    print(os.environ.get("FAKE_GH_ISSUES", "[]"))
elif a[:2] == ["label", "list"]:
    print(json.dumps([{"name": "audit"}]))
elif a[:2] == ["issue", "create"]:
    n = sum(1 for c in calls if c[:2] == ["issue", "create"])
    print("https://github.com/acme/shop/issues/%d" % (100 + n))
'''


def finding(fid, title, sev, path, line, status="open", **extra):
    return {"id": fid, "title": title, "severity": sev, "confidence": "confirmed-code", "area": fid.split("-")[0],
            "status": status, "locations": [{"path": path, "line": line}], **extra}


def main() -> int:
    checks = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        out = tmp / "audit"
        out.mkdir()
        findings = [
            finding("SEC-001", "SQL injection in item search", "critical", "app/routers/items.py", 20,
                    description="The search term is put into the SQL string.", fix="Use bound parameters.",
                    fix_example={"language": "python", "before": 'text(f"... {q}")', "after": 'text("... :q")'}),
            finding("SEC-002", "Webhook without signature check", "high", "app/routers/billing.py", 34,
                    evidence={"snippet": "postgres://app:hunter2secret@db/items"}),
            finding("SEC-003", "Missing security headers", "low", "app/main.py", 9),
            finding("PAY-001", "Amount from request body", "high", "app/routers/billing.py", 25, status="accepted-risk"),
            finding("DATA-001", "Price stored as float", "medium", "app/models.py", 20, status="needs-verification"),
        ]
        doc = {"schema_version": "1.0", "project": {"name": "shop", "commit": "abc123def4567890"},
               "generated_at": "2026-12-22T00:00:00+00:00", "findings": findings}
        (out / "findings.json").write_text(json.dumps(doc), encoding="utf-8")

        def run(*args, env=None):
            return subprocess.run([sys.executable, str(EXPORT), str(out), *args], capture_output=True, text=True,
                                  encoding="utf-8", env={**os.environ, **(env or {})})

        r = run("--repo", "acme/shop")
        issues = json.loads((out / "issues" / "issues.json").read_text(encoding="utf-8"))
        ids = [i["id"] for i in issues]
        checks["preview exits 0 and sends nothing"] = r.returncode == 0 and "Preview only" in r.stdout
        checks["medium+ open findings only, most severe first (no low, no accepted risk)"] = ids == [
            "SEC-001", "SEC-002", "DATA-001"]
        first = issues[0]
        checks["labels: audit, severity:*, area:*"] = first["labels"] == ["audit", "severity:critical", "area:SEC"]
        checks["title carries the severity"] = first["title"] == "[Critical] SQL injection in item search"
        checks["body has fix, before/after code and a link to the line at the audited commit"] = all(
            s in first["body"] for s in ("Use bound parameters.", 'text("... :q")',
                                         "https://github.com/acme/shop/blob/abc123def4567890/app/routers/items.py#L20"))
        checks["body carries the hidden fingerprint"] = f"aas-fingerprint: {first['fingerprint']}" in first["body"]
        sec2 = next(i for i in issues if i["id"] == "SEC-002")
        blob = (out / "issues" / "SEC-002.md").read_text(encoding="utf-8") + sec2["body"]
        checks["secret-looking values are redacted"] = "hunter2secret" not in blob and "[redacted]" in blob
        checks["needs-verification findings say so"] = "could not fully confirm" in issues[2]["body"]
        checks["one preview file per issue"] = sorted(p.name for p in (out / "issues").glob("*.md")) == [
            "DATA-001.md", "SEC-001.md", "SEC-002.md"]

        r = run("--min-severity", "high")
        checks["--min-severity high keeps critical and high"] = [i["id"] for i in json.loads(
            (out / "issues" / "issues.json").read_text(encoding="utf-8"))] == ["SEC-001", "SEC-002"]
        checks["--create without --repo is refused"] = run("--create").returncode == 2
        checks["bad --repo is refused"] = run("--repo", "not a repo").returncode == 2

        fake = tmp / "fake_gh.py"
        fake.write_text(FAKE_GH, encoding="utf-8")
        log = tmp / "gh_log.json"
        tracked = json.dumps([{"number": 7, "url": "https://github.com/acme/shop/issues/7",
                               "body": f"old text\n<!-- aas-fingerprint: {first['fingerprint']} -->"}])
        env = {"AAS_GH": f'"{sys.executable}" "{fake.as_posix()}"', "FAKE_GH_LOG": str(log), "FAKE_GH_ISSUES": tracked}
        r = run("--create", "--repo", "acme/shop", env=env)
        calls = json.loads(log.read_text())
        creates = [c for c in calls if c[:2] == ["issue", "create"]]
        label_creates = sorted(c[2] for c in calls if c[:2] == ["label", "create"])
        checks["--create opens only untracked findings (SEC-001 already has #7)"] = (
            r.returncode == 0 and len(creates) == 2 and "already tracked in https://github.com/acme/shop/issues/7" in r.stdout)
        checks["missing labels are created, existing 'audit' is not"] = label_creates == [
            "area:DATA", "area:SEC", "severity:high", "severity:medium"]
        checks["issue create gets title, labels and a body file"] = all(
            "--body-file" in c and "--label" in c and "--title" in c for c in creates)
        created = json.loads((out / "issues" / "created.json").read_text())
        checks["created.json records the new issue urls"] = [c["id"] for c in created] == ["SEC-002", "DATA-001"] and \
            created[0]["url"].startswith("https://github.com/acme/shop/issues/")
        checks["temporary body files are removed"] = not list((out / "issues").glob("*.body.md"))
        checks["issue list is not filtered by label (label search can lag behind new issues)"] = all(
            "--label" not in c for c in calls if c[:2] == ["issue", "list"])
        # GitHub has not indexed the new issues yet: the repo still only lists #7.
        r = run("--create", "--repo", "acme/shop", env=env)
        calls2 = json.loads(log.read_text())
        checks["a re-run right away opens nothing new (created.json remembers earlier runs)"] = (
            r.returncode == 0 and sum(1 for c in calls2 if c[:2] == ["issue", "create"]) == 2 and "Created 0" in r.stdout)
        checks["created.json keeps earlier records"] = len(json.loads((out / "issues" / "created.json").read_text())) == 2
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
