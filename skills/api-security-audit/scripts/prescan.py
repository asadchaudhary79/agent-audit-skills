#!/usr/bin/env python3
"""Tools-first prescan: run deterministic scanners before the agent reads code.

Runs whatever of these is installed and writes normalised *candidates* for the agent to triage:
  semgrep   with this pack's local rules (assets/semgrep/agent-audit.yml), --metrics=off, offline
  gitleaks  secrets in files and git history, always with --redact (values never stored)
  hadolint  Dockerfile lint
  zizmor    GitHub Actions security (--offline)
  squawk    Postgres migration safety (locks, destructive changes)
Only with --allow-network (sends package names and versions, never code):
  osv-scanner, npm audit, pip-audit

Output: OUTPUT_DIR/prescan/candidates.json, OUTPUT_DIR/prescan/summary.md and raw tool output.
A candidate is NOT a finding: confirm or reject each one by reading the code, then record real
issues in findings.json. Missing tools are listed with an install hint; nothing is installed here.

Usage:
    python3 prescan.py [repo_root] --out <OUTPUT_DIR> [--allow-network] [--only semgrep,gitleaks]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULE_CANDIDATES = [HERE.parent / "assets" / "semgrep" / "agent-audit.yml",
                   HERE.parent / "semgrep" / "agent-audit.yml",
                   HERE.parent.parent / "shared" / "semgrep" / "agent-audit.yml"]
HINTS = {
    "semgrep": "pipx install semgrep  (or: pip install semgrep)",
    "gitleaks": "https://github.com/gitleaks/gitleaks#installing (brew install gitleaks / scoop install gitleaks)",
    "hadolint": "https://github.com/hadolint/hadolint#install (brew install hadolint / scoop install hadolint)",
    "zizmor": "pipx install zizmor  (or: brew install zizmor)",
    "squawk": "npm install -g squawk-cli  (or: pip install squawk-cli)",
    "osv-scanner": "https://google.github.io/osv-scanner/installation/",
    "pip-audit": "pipx install pip-audit",
}
SEV = {"ERROR": "high", "WARNING": "medium", "INFO": "low", "error": "high", "warning": "medium",
       "info": "low", "style": "info", "High": "high", "Medium": "medium", "Low": "low",
       "CRITICAL": "critical", "HIGH": "high", "MEDIUM": "medium", "LOW": "low"}


def run(cmd: list[str], cwd: Path, timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def tool_semgrep(root: Path, raw: Path, cands: list) -> str:
    rules = next((r for r in RULE_CANDIDATES if r.exists()), None)
    if not rules:
        return "skipped: rules file not found"
    out = raw / "semgrep.json"
    p = run(["semgrep", "scan", "--config", str(rules), "--metrics=off", "--disable-version-check",
             "--json", "--quiet", "--exclude", "node_modules", "--exclude", "docs/audit", "-o", str(out), "."], root)
    if not out.exists():
        return f"failed: {p.stderr.strip()[:200]}"
    data = json.loads(out.read_text(encoding="utf-8"))
    for r in data.get("results", []):  # never keep matched source lines: they can contain secrets
        (r.get("extra") or {}).pop("lines", None)
        (r.get("extra") or {}).pop("fix", None)
    out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    for r in data.get("results", []):
        meta = (r.get("extra") or {}).get("metadata") or {}
        cands.append({"tool": "semgrep", "rule": r["check_id"].split(".")[-1], "path": r["path"],
                      "line": r["start"]["line"], "severity": SEV.get(r["extra"].get("severity"), "medium"),
                      "area": meta.get("area", "SEC"), "cwe": meta.get("cwe", []), "owasp": meta.get("owasp", []),
                      "message": " ".join(r["extra"].get("message", "").split())})
    return f"ok: {len(data.get('results', []))} hits, {len(data.get('errors', []))} errors"


def tool_gitleaks(root: Path, raw: Path, cands: list) -> str:
    out = raw / "gitleaks.json"
    is_git = (root / ".git").exists()
    attempts = ([["gitleaks", "git", "--redact", "--no-banner", "--report-format", "json", "--report-path", str(out), "."],
                 ["gitleaks", "detect", "--redact", "--no-banner", "--report-format", "json", "--report-path", str(out), "--source", "."]]
                if is_git else
                [["gitleaks", "dir", "--redact", "--no-banner", "--report-format", "json", "--report-path", str(out), "."],
                 ["gitleaks", "detect", "--no-git", "--redact", "--no-banner", "--report-format", "json", "--report-path", str(out), "--source", "."]])
    for cmd in attempts:
        p = run(cmd, root)
        if out.exists():
            break
    if not out.exists():
        return f"failed: {p.stderr.strip()[:200]}"
    data = json.loads(out.read_text(encoding="utf-8") or "[]")
    safe = []
    for r in data:
        item = {"rule": r.get("RuleID"), "path": r.get("File"), "line": r.get("StartLine"),
                "commit": (r.get("Commit") or "")[:10], "description": r.get("Description")}
        safe.append(item)
        cands.append({"tool": "gitleaks", "rule": item["rule"], "path": item["path"], "line": item["line"],
                      "severity": "high", "area": "SEC", "cwe": ["CWE-798"], "owasp": ["A02:2025"],
                      "message": f"Possible secret ({item['description']})" + (f" in commit {item['commit']}" if item["commit"] else "")})
    out.write_text(json.dumps(safe, indent=2), encoding="utf-8")  # keep only redacted metadata
    return f"ok: {len(data)} possible secrets (values redacted)"


def tool_hadolint(root: Path, raw: Path, cands: list) -> str:
    files = [p for p in root.rglob("Dockerfile*") if "node_modules" not in p.parts]
    if not files:
        return "skipped: no Dockerfile"
    n = 0
    for f in files:
        p = run(["hadolint", "-f", "json", str(f.relative_to(root))], root)
        try:
            data = json.loads(p.stdout or "[]")
        except json.JSONDecodeError:
            continue
        for r in data:
            n += 1
            cands.append({"tool": "hadolint", "rule": r.get("code"), "path": r.get("file"), "line": r.get("line"),
                          "severity": SEV.get(r.get("level"), "low"), "area": "OPS", "message": r.get("message")})
    return f"ok: {n} hits"


def tool_zizmor(root: Path, raw: Path, cands: list) -> str:
    wf = root / ".github" / "workflows"
    if not wf.exists():
        return "skipped: no GitHub workflows"
    out = raw / "zizmor.json"
    p = run(["zizmor", "--offline", "--format", "json", str(wf.relative_to(root))], root)
    out.write_text(p.stdout or "[]", encoding="utf-8")
    try:
        data = json.loads(p.stdout or "[]")
    except json.JSONDecodeError:
        return f"failed: {p.stderr.strip()[:200]}"
    for r in data:
        loc = ((r.get("locations") or [{}])[0].get("symbolic") or {}).get("key", {})
        concrete = ((r.get("locations") or [{}])[0].get("concrete") or {}).get("location", {})
        path = (loc.get("Local") or {}).get("given_path") if isinstance(loc, dict) else None
        cands.append({"tool": "zizmor", "rule": r.get("ident"), "path": path,
                      "line": ((concrete.get("start_point") or {}).get("row", 0) + 1) or None,
                      "severity": SEV.get((r.get("determinations") or {}).get("severity"), "medium"),
                      "area": "OPS", "message": r.get("desc")})
    return f"ok: {len(data)} hits"


def tool_squawk(root: Path, raw: Path, cands: list) -> str:
    sql = [p for p in root.rglob("*.sql") if "migration" in str(p).lower() and "node_modules" not in p.parts]
    if not sql:
        return "skipped: no SQL migrations"
    p = run(["squawk", "--reporter", "json", *[str(s.relative_to(root)) for s in sql]], root)
    (raw / "squawk.json").write_text(p.stdout or "[]", encoding="utf-8")
    try:
        data = json.loads(p.stdout or "[]")
    except json.JSONDecodeError:
        return f"failed: {p.stderr.strip()[:200]}"
    for r in data:
        cands.append({"tool": "squawk", "rule": r.get("rule_name"), "path": r.get("file"), "line": r.get("line"),
                      "severity": "medium", "area": "DATA", "message": r.get("message")})
    return f"ok: {len(data)} hits"


def tool_osv(root: Path, raw: Path, cands: list) -> str:
    out = raw / "osv.json"
    p = run(["osv-scanner", "scan", "source", "-r", "--format", "json", "--output", str(out), "."], root)
    if not out.exists():
        return f"failed: {p.stderr.strip()[:200]}"
    data = json.loads(out.read_text(encoding="utf-8") or "{}")
    n = 0
    for res in data.get("results", []):
        src = (res.get("source") or {}).get("path")
        for pkg in res.get("packages", []):
            for v in pkg.get("vulnerabilities", []):
                n += 1
                cands.append({"tool": "osv-scanner", "rule": v.get("id"), "path": src, "line": None,
                              "severity": "high", "area": "DEP",
                              "message": f"{pkg['package']['name']}@{pkg['package'].get('version')}: {v.get('summary', '')}"})
    return f"ok: {n} vulnerabilities"


def tool_pip_audit(root: Path, raw: Path, cands: list) -> str:
    req = root / "requirements.txt"
    if not req.exists():
        return "skipped: no requirements.txt"
    p = run(["pip-audit", "-r", "requirements.txt", "-f", "json"], root)
    (raw / "pip-audit.json").write_text(p.stdout or "{}", encoding="utf-8")
    try:
        data = json.loads(p.stdout or "{}")
    except json.JSONDecodeError:
        return f"failed: {p.stderr.strip()[:200]}"
    n = 0
    for dep in data.get("dependencies", []):
        for v in dep.get("vulns", []):
            n += 1
            cands.append({"tool": "pip-audit", "rule": v.get("id"), "path": "requirements.txt", "line": None,
                          "severity": "high", "area": "DEP", "message": f"{dep['name']} {dep.get('version')}: fixed in {v.get('fix_versions')}"})
    return f"ok: {n} vulnerabilities"


def tool_npm_audit(root: Path, raw: Path, cands: list) -> str:
    if not (root / "package-lock.json").exists():
        return "skipped: no package-lock.json"
    p = run(["npm", "audit", "--json", "--omit=dev"], root)
    (raw / "npm-audit.json").write_text(p.stdout or "{}", encoding="utf-8")
    try:
        data = json.loads(p.stdout or "{}")
    except json.JSONDecodeError:
        return f"failed: {p.stderr.strip()[:200]}"
    n = 0
    for name, v in (data.get("vulnerabilities") or {}).items():
        n += 1
        cands.append({"tool": "npm-audit", "rule": name, "path": "package-lock.json", "line": None,
                      "severity": SEV.get(v.get("severity", "").upper(), "medium"), "area": "DEP",
                      "message": f"{name} {v.get('range', '')} ({v.get('severity')})"})
    return f"ok: {n} vulnerable packages"


OFFLINE = {"semgrep": tool_semgrep, "gitleaks": tool_gitleaks, "hadolint": tool_hadolint,
           "zizmor": tool_zizmor, "squawk": tool_squawk}
NETWORK = {"osv-scanner": tool_osv, "pip-audit": tool_pip_audit, "npm": tool_npm_audit}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=".", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--allow-network", action="store_true",
                    help="also run dependency scanners that query vulnerability databases (sends package names/versions)")
    ap.add_argument("--only", help="comma-separated tool names")
    args = ap.parse_args()
    raw = args.out / "prescan"
    raw.mkdir(parents=True, exist_ok=True)
    tools = dict(OFFLINE)
    if args.allow_network:
        tools.update(NETWORK)
    if args.only:
        keep = set(args.only.split(","))
        tools = {k: v for k, v in tools.items() if k in keep}
    cands: list[dict] = []
    status: dict[str, str] = {}
    for name, fn in tools.items():
        if not shutil.which(name):
            status[name] = f"not installed — {HINTS.get(name, '')}"
            continue
        try:
            status[name] = fn(args.root, raw, cands)
        except subprocess.TimeoutExpired:
            status[name] = "failed: timeout"
        except Exception as e:  # one tool must not stop the others
            status[name] = f"failed: {e}"
    if not args.allow_network:
        status["dependency CVE scanners"] = "not run (offline). Re-run with --allow-network if the user agrees."
    for i, c in enumerate(cands, 1):
        c["candidate_id"] = f"C{i:03d}"
        if isinstance(c.get("path"), str):  # repo-relative POSIX paths on every OS (Windows tools emit "\\")
            c["path"] = c["path"].replace("\\", "/").removeprefix("./")
    (raw / "candidates.json").write_text(json.dumps({"tools": status, "candidates": cands}, indent=2), encoding="utf-8")
    md = ["# Prescan candidates", "", "Candidates are leads, not findings: confirm each in the code.", "",
          "| Tool | Status |", "|---|---|"] + [f"| {k} | {v} |" for k, v in status.items()]
    md += ["", "| ID | Tool | Rule | Severity | Location | Message |", "|---|---|---|---|---|---|"]
    md += [f"| {c['candidate_id']} | {c['tool']} | {c['rule']} | {c['severity']} | {c['path']}:{c['line'] or ''} | "
           f"{(c['message'] or '').replace('|', '/')[:140]} |" for c in cands]
    (raw / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(f"- {k}: {v}" for k, v in status.items()))
    print(f"{len(cands)} candidates → {raw / 'candidates.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
