#!/usr/bin/env python3
"""Score an audit run against a fixture's ground truth.

Reads the `findings.json` (or `findings.csv`) an audit skill wrote (see shared/findings-format.md) and compares it with
`fixtures/expected/<fixture>.json`. Reports recall (planted bugs found), decoy false positives,
under-rated severities, unmatched findings, and whether any fake secret value leaked into the reports.

Usage:
    python3 scripts/score_fixture.py --findings <OUTPUT_DIR>/findings.csv \
        [--expected fixtures/expected/vulnerable-shop.json] [--skill security-audit] \
        [--reports <OUTPUT_DIR>] [--min-recall 0.8] [--json result.json]

Exit code 1 if recall is below --min-recall, a decoy is flagged, or a secret value leaked.
No third-party packages needed.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EXPECTED = ROOT / "fixtures" / "expected" / "vulnerable-shop.json"
SEV_ALIASES = {"crit": "critical", "hi": "high", "med": "medium", "moderate": "medium", "informational": "info"}


def norm_sev(value: str) -> str:
    v = re.sub(r"[^a-z]", "", (value or "").lower())
    v = SEV_ALIASES.get(v, v)
    return v if v in {"info", "low", "medium", "high", "critical"} else "unknown"


def norm_path(value: str) -> str:
    return (value or "").replace("\\", "/").lower()


def load_findings(path: Path) -> list[dict]:
    if path.suffix == ".json":
        doc = json.loads(path.read_text(encoding="utf-8"))
        rows = []
        for f in doc.get("findings", []):
            locs = "; ".join(l.get("path", "") + (f":{l['line']}" if l.get("line") else "") + (f" ({l['symbol']})" if l.get("symbol") else "")
                             for l in f.get("locations", [])) or "(project)"
            rows.append({"id": f["id"], "title": f.get("title", ""), "severity": f.get("severity", ""),
                         "location": locs, "area": f.get("area", ""), "status": f.get("status", "")})
        path_rows = rows
    else:
        with path.open(newline="", encoding="utf-8-sig") as f:
            path_rows = list(csv.DictReader(f))
    rows = path_rows
    if not rows:
        return []
    missing = {"id", "title", "severity", "location"} - set(rows[0].keys())
    if missing:
        sys.exit(f"score_fixture: {path} is missing columns {sorted(missing)}")
    for r in rows:
        r["_sev"] = norm_sev(r.get("severity", ""))
        r["_loc"] = norm_path(r.get("location", ""))
        r["_text"] = f"{r.get('title', '')} {r.get('location', '')} {r.get('area', '')}".lower()
    return rows


def file_match(files: list[str], loc: str, text: str) -> bool:
    for f in files:
        if f == "(project)":
            return True
        f_low = f.lower()
        if f_low in loc or f_low in text:
            return True
    return False


def pattern_match(patterns: list[str], text: str) -> bool:
    return any(re.search(p, text, re.I) for p in patterns)


def score(expected: dict, findings: list[dict], skill: str | None) -> dict:
    order = expected["severity_order"]
    bugs = [b for b in expected["bugs"] if skill is None or skill in b["skills"]]
    used: set[str] = set()
    results = []
    for bug in bugs:
        hits = [f for f in findings
                if file_match(bug["files"], f["_loc"], f["_text"]) and pattern_match(bug["patterns"], f["_text"])]
        if hits:
            best = max(hits, key=lambda f: order.index(f["_sev"]) if f["_sev"] in order else -1)
            used.update(h["id"] for h in hits)
            under = best["_sev"] in order and order.index(best["_sev"]) < order.index(bug["severity_min"])
            results.append({"bug": bug["id"], "found": True, "finding": best["id"], "severity": best["_sev"],
                            "severity_min": bug["severity_min"], "underrated": under})
        else:
            results.append({"bug": bug["id"], "found": False, "title": bug["title"], "severity_min": bug["severity_min"]})

    false_positives = []
    for decoy in expected.get("decoys", []):
        for f in findings:
            if f["id"] in used:
                continue
            if file_match(decoy["files"], f["_loc"], f["_text"]) and pattern_match(decoy["patterns"], f["_text"]):
                # whole-file decoys only count when the finding points at that file specifically
                if decoy["patterns"] == [".*"] and not any(x.lower() in f["_loc"] for x in decoy["files"]):
                    continue
                false_positives.append({"decoy": decoy["id"], "finding": f["id"], "title": f.get("title", "")})

    if expected.get("clean"):
        cap = order.index(expected.get("max_allowed_severity", "low"))
        ignore = set(expected.get("ignore_areas", []))
        for f in findings:
            area = (f.get("area") or f["id"].split("-")[0]).upper()
            if f["_sev"] in order and order.index(f["_sev"]) > cap and area not in ignore \
                    and (f.get("status") or "").lower() not in ("accepted-risk", "accepted risk", "fixed"):
                false_positives.append({"decoy": "CLEAN", "finding": f["id"], "title": f.get("title", "")})

    fp_ids = {x["finding"] for x in false_positives}
    unmatched = [{"finding": f["id"], "title": f.get("title", ""), "location": f.get("location", "")}
                 for f in findings if f["id"] not in used and f["id"] not in fp_ids]
    found = sum(r["found"] for r in results)
    return {
        "skill": skill or "all",
        "expected": len(bugs),
        "found": found,
        "recall": round(found / len(bugs), 3) if bugs else None,
        "precision_proxy": round(1 - len(false_positives) / len(findings), 3) if findings else None,
        "underrated": [r["bug"] for r in results if r.get("underrated")],
        "missed": [r for r in results if not r["found"]],
        "false_positives": false_positives,
        "unmatched_findings": unmatched,
        "total_findings": len(findings),
        "results": results,
    }


def leak_check(expected: dict, reports_dir: Path | None) -> list[str]:
    if not reports_dir or not reports_dir.exists():
        return []
    leaks = []
    secrets = expected.get("fake_secret_values", [])
    for p in reports_dir.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".md", ".csv", ".json", ".sarif", ".html", ".txt"}:
            text = p.read_text(encoding="utf-8", errors="ignore")
            leaks += [f"{p.relative_to(reports_dir)}: contains '{s[:4]}…'" for s in secrets if s in text]
    return leaks


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--findings", required=True, type=Path)
    ap.add_argument("--expected", default=DEFAULT_EXPECTED, type=Path)
    ap.add_argument("--skill", help="only count bugs this skill is expected to find")
    ap.add_argument("--reports", type=Path, help="report folder to scan for leaked secret values")
    ap.add_argument("--min-recall", type=float, default=0.0)
    ap.add_argument("--json", type=Path, help="write full results as JSON")
    args = ap.parse_args()

    expected = json.loads(args.expected.read_text(encoding="utf-8"))
    findings = load_findings(args.findings)
    res = score(expected, findings, args.skill)
    res["secret_leaks"] = leak_check(expected, args.reports or args.findings.parent)

    print(f"Fixture: {expected['fixture']}   Skill filter: {res['skill']}")
    if expected.get("clean"):
        print(f"Clean fixture: findings above '{expected.get('max_allowed_severity', 'low')}' count as false positives")
    else:
        print(f"Recall: {res['found']}/{res['expected']} = {res['recall']}")
    print(f"Findings in report: {res['total_findings']}   Decoy false positives: {len(res['false_positives'])}"
          f"   Unmatched (review manually): {len(res['unmatched_findings'])}")
    if res["underrated"]:
        print("Severity too low for: " + ", ".join(res["underrated"]))
    for m in res["missed"]:
        print(f"  MISSED {m['bug']} ({m['severity_min']}+): {m['title']}")
    for fp in res["false_positives"]:
        print(f"  FALSE POSITIVE {fp['finding']} on decoy {fp['decoy']}: {fp['title']}")
    for leak in res["secret_leaks"]:
        print(f"  SECRET LEAK {leak}")
    if args.json:
        args.json.write_text(json.dumps(res, indent=2), encoding="utf-8")

    failed = (res["recall"] is not None and res["recall"] < args.min_recall) or res["false_positives"] or res["secret_leaks"]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
