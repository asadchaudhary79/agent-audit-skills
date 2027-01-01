#!/usr/bin/env python3
"""End-to-end test of the helper-script chain on every fixture (CI, no agent):

recon.py → prescan.py → candidates turned into findings.json (as an agent would after triage, but
accepting every candidate) → verify_findings.py → findings_convert.py → score_fixture.py.

It proves the scripts work together and prints a *tools-only* baseline: the recall a run gets with
no agent reasoning at all. A skill run with an agent should beat this baseline.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "shared" / "scripts"
sys.path.insert(0, str(ROOT / "scripts"))
import score_fixture as sf  # noqa: E402

AREA_PREFIX = {"SEC": "SEC", "PAY": "PAY", "OPS": "OPS", "QUAL": "QUAL", "DATA": "DATA", "DEP": "DEP"}


def py(script: str, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(S / script), *args], cwd=cwd, capture_output=True, text=True)


def run_fixture(name: str, tmp: Path) -> dict:
    repo = tmp / name
    shutil.copytree(ROOT / "fixtures" / name, repo)
    for a in (["init", "-q"], ["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "i"]):
        subprocess.run(["git", *a], cwd=repo, check=True)
    out = Path("docs/audit/run")
    assert py("recon.py", ".", "--out", str(out), "--quiet", cwd=repo).returncode == 0
    assert py("prescan.py", ".", "--out", str(out), "--only", "semgrep,gitleaks", cwd=repo).returncode == 0
    cands = json.loads((repo / out / "prescan" / "candidates.json").read_text())["candidates"]
    counters: dict[str, int] = {}
    findings = []
    for c in cands:
        prefix = AREA_PREFIX.get(c.get("area", "SEC"), "SEC")
        counters[prefix] = counters.get(prefix, 0) + 1
        lines = (repo / c["path"]).read_text(encoding="utf-8", errors="ignore").splitlines()
        snippet = lines[c["line"] - 1].strip() if c.get("line") and c["line"] <= len(lines) else ""
        findings.append({
            "id": f"{prefix}-{counters[prefix]:03d}", "title": f"{c['rule']}: {c['message'][:110]}",
            "severity": c["severity"] if c["severity"] in sf.SEV_ALIASES.values() or c["severity"] in
            ("info", "low", "medium", "high", "critical") else "medium",
            "confidence": "confirmed-code", "area": prefix, "status": "open",
            "locations": [{"path": c["path"], "line": c["line"]}],
            # like an agent following the rules: no snippet for secret-type hits (verify would flag it)
            "evidence": {"snippet": snippet} if snippet and not any(w in c["rule"] for w in ("secret", "connection"))
            and c["tool"] != "gitleaks" else {},
            "refs": [c["candidate_id"]],
        })
    doc = {"schema_version": "1.0", "project": {"name": name}, "generated_at": "2026-12-21T00:00:00+00:00",
           "findings": findings}
    (repo / out / "findings.json").write_text(json.dumps(doc), encoding="utf-8")
    verify = py("verify_findings.py", str(out), "--root", ".", cwd=repo)
    conv = py("findings_convert.py", str(out), cwd=repo)
    expected = json.loads((ROOT / "fixtures" / "expected" / f"{name}.json").read_text())
    res = sf.score(expected, sf.load_findings(repo / out / "findings.json"), None)
    area = {b["id"]: b["area"] for b in expected.get("bugs", [])}
    by_area: dict[str, list[int]] = {}
    for x in res["results"]:
        n = by_area.setdefault(area[x["bug"]], [0, 0])
        n[0] += x["found"]
        n[1] += 1
    leaks = sf.leak_check(expected, repo / out)
    return {"fixture": name, "candidates": len(cands), "verify_rc": verify.returncode, "verify": verify.stdout.splitlines()[:1],
            "convert_rc": conv.returncode, "recall": res["recall"], "found": res["found"], "expected": res["expected"],
            "by_area": by_area,
            "false_positives": len(res["false_positives"]), "leaks": leaks,
            "sarif": (repo / out / "findings.sarif").exists()}


def main() -> int:
    if not shutil.which("semgrep"):
        print("- semgrep not installed: pipeline test skipped")
        return 0
    checks, rows = {}, []
    with tempfile.TemporaryDirectory() as d:
        for name in ("vulnerable-shop", "express-mongo-api", "python-api", "clean-shop"):
            r = run_fixture(name, Path(d))
            rows.append(r)
            checks[f"{name}: every candidate verifies against the code"] = r["verify_rc"] == 0
            checks[f"{name}: findings.json valid, CSV + SARIF generated"] = r["convert_rc"] == 0 and r["sarif"]
            checks[f"{name}: no decoy/clean false positives from tools"] = r["false_positives"] == 0
            checks[f"{name}: no secret values in reports"] = not r["leaks"]
    print("Tools-only baseline (no agent reasoning):")
    for r in rows:
        rec = f"{r['found']}/{r['expected']} = {r['recall']}" if r["expected"] else "n/a (clean)"
        print(f"  {r['fixture']:<18} candidates {r['candidates']:>3}  recall {rec}  FPs {r['false_positives']}")
        if r["by_area"]:
            print("    by area: " + ", ".join(f"{a} {n[0]}/{n[1]}" for a, n in sorted(r["by_area"].items())))
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
