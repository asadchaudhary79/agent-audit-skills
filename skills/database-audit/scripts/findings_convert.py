#!/usr/bin/env python3
"""Validate OUTPUT_DIR/findings.json and generate findings.csv and findings.sarif from it.

findings.json is the single source of truth for an audit (schema: findings.schema.json). This script:
  * checks required fields and allowed values (no third-party packages needed);
  * adds a stable `fingerprint` to findings that have none (used to compare audits over time);
  * writes findings.csv (for spreadsheets / Jira import) and findings.sarif (SARIF 2.1.0 for
    GitHub code scanning).

Usage:
    python3 findings_convert.py <OUTPUT_DIR>              # json -> csv + sarif
    python3 findings_convert.py <OUTPUT_DIR> --from-csv   # build a minimal findings.json from findings.csv
    python3 findings_convert.py <OUTPUT_DIR> --check      # validate only; exit 1 on errors
    python3 findings_convert.py <OUTPUT_DIR> --merge      # merge findings.<area>.json partials (parallel
                                                          # sub-agents) into findings.json, then convert
    Options: --root <repo root, default .>  (reads <root>/.audit-ignore.yml for accepted risks)
             --reset-suppressed  first reopen findings an earlier run suppressed, so only <root>'s ignore
                                 file applies (CI uses this with the base branch's .audit-ignore.yml)

Read-only for everything outside OUTPUT_DIR. No network.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

SEVERITIES = ["info", "low", "medium", "high", "critical"]
CONFIDENCE = {"confirmed-live": "Confirmed live (read-only)", "confirmed-code": "Confirmed in code",
              "possible": "Possible — needs verification"}
STATUS = {"open": "Open", "fixed": "Fixed", "accepted-risk": "Accepted risk",
          "needs-verification": "Needs verification", "wont-fix": "Won't fix"}
AREAS = {"SEC", "PAY", "DATA", "ARCH", "QUAL", "PERF", "TEST", "OPS", "DEP", "DOC", "CMP", "CHG",
         "API", "THR", "TEN", "AGT", "A11Y", "AI"}
SECURITY_AREAS = ("SEC", "PAY", "CMP", "DEP", "API", "THR", "TEN", "AGT", "AI")
PRIORITY = {"critical": "P0", "high": "P1", "medium": "P2", "low": "P3", "info": "Note"}
SARIF_LEVEL = {"critical": "error", "high": "error", "medium": "warning", "low": "note", "info": "note"}
SECURITY_SEVERITY = {"critical": "9.5", "high": "8.0", "medium": "5.5", "low": "2.5", "info": "0.0"}
ID_RE = re.compile(r"^(SEC|PAY|DATA|ARCH|QUAL|PERF|TEST|OPS|DEP|DOC|CMP|CHG|API|THR|TEN|AGT|A11Y|AI)-\d{3,}$")
CSV_HEADER = ["id", "title", "severity", "confidence", "area", "effort", "location", "status", "client_priority"]
TOOL_URI = "https://github.com/asadchaudhary79/agent-audit-skills"


def fingerprint(f: dict) -> str:
    """Stable across re-audits: area + first path + symbol + normalised title words (no line numbers)."""
    loc = (f.get("locations") or [{}])[0]
    words = " ".join(sorted(set(re.findall(r"[a-z0-9]{3,}", f.get("title", "").lower()))))
    raw = "|".join([f.get("area", ""), loc.get("path", ""), loc.get("symbol", ""), words])
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def validate(doc: dict) -> list[str]:
    errs = []
    for key in ("schema_version", "project", "generated_at", "findings"):
        if key not in doc:
            errs.append(f"top-level: missing '{key}'")
    seen = set()
    for i, f in enumerate(doc.get("findings", [])):
        tag = f.get("id", f"#{i}")
        for key in ("id", "title", "severity", "confidence", "area", "status", "locations"):
            if key not in f:
                errs.append(f"{tag}: missing '{key}'")
        if "id" in f:
            if not ID_RE.match(f["id"]):
                errs.append(f"{tag}: id must look like SEC-001")
            if f["id"] in seen:
                errs.append(f"{tag}: duplicate id")
            seen.add(f["id"])
        if f.get("severity") not in SEVERITIES:
            errs.append(f"{tag}: severity must be one of {SEVERITIES}")
        if f.get("confidence") not in CONFIDENCE:
            errs.append(f"{tag}: confidence must be one of {list(CONFIDENCE)}")
        if f.get("status") not in STATUS:
            errs.append(f"{tag}: status must be one of {list(STATUS)}")
        if f.get("area") not in AREAS:
            errs.append(f"{tag}: area must be one of {sorted(AREAS)}")
        for loc in f.get("locations", []):
            if not isinstance(loc, dict) or not loc.get("path"):
                errs.append(f"{tag}: every location needs a 'path'")
            elif loc["path"].startswith("/") or re.match(r"^[A-Za-z]:\\", loc["path"]):
                errs.append(f"{tag}: location path must be relative to the repo root ({loc['path']})")
        cvss = (f.get("standards") or {}).get("cvss_4_vector")
        if cvss and not cvss.startswith("CVSS:4.0/"):
            errs.append(f"{tag}: cvss_4_vector must start with CVSS:4.0/")
    return errs


def parse_ignore_file(path: Path) -> list[dict]:
    """Parse the small YAML subset used by .audit-ignore.yml: a list of flat key: value mappings."""
    entries, cur = [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split(" #", 1)[0].rstrip() if not raw.lstrip().startswith("#") else ""
        if not line.strip():
            continue
        m = re.match(r"^\s*-\s+([A-Za-z_]+)\s*:\s*(.*)$", line)
        if m:
            cur = {}
            entries.append(cur)
        else:
            m = re.match(r"^\s+([A-Za-z_]+)\s*:\s*(.*)$", line)
        if m and cur is not None:
            cur[m.group(1)] = m.group(2).strip().strip("'\"")
    return entries


def apply_ignores(doc: dict, root: Path, today: str | None = None) -> list[str]:
    path = root / ".audit-ignore.yml"
    if not path.exists():
        return []
    today = today or dt.date.today().isoformat()
    notes = []
    for e in parse_ignore_file(path):
        expired = bool(e.get("expires")) and e["expires"] < today
        for f in doc["findings"]:
            hit = (e.get("fingerprint") and e["fingerprint"] == f.get("fingerprint")) or (
                e.get("id") == f["id"] and (not e.get("path") or any(l.get("path") == e["path"] for l in f.get("locations", []))))
            if not hit:
                continue
            if expired:
                notes.append(f"{f['id']}: accepted risk expired on {e['expires']} — reported as open again")
                if f.get("status") == "accepted-risk":
                    f["status"] = "open"
                f.pop("suppressed", None)
                continue
            if not e.get("reason"):
                notes.append(f"{f['id']}: ignore entry has no reason — not applied")
                continue
            f["status"] = "accepted-risk"
            f["suppressed"] = {k: e[k] for k in ("reason", "owner", "expires") if e.get(k)}
            notes.append(f"{f['id']}: accepted risk ({e['reason']})")
    return notes


def reset_suppressed(doc: dict) -> list[str]:
    """Undo suppressions from an earlier run, so only the ignore file applied next counts."""
    notes = []
    for f in doc["findings"]:
        if f.pop("suppressed", None) is not None and f.get("status") == "accepted-risk":
            f["status"] = "open"
            notes.append(f"{f['id']}: earlier suppression cleared")
    return notes


def location_text(f: dict) -> str:
    locs = f.get("locations") or []
    if not locs:
        return "(project)"
    parts = []
    for loc in locs[:3]:
        s = loc["path"] + (f":{loc['line']}" if loc.get("line") else "")
        if loc.get("symbol"):
            s += f" ({loc['symbol']})"
        parts.append(s)
    return "; ".join(parts)


def to_csv(doc: dict, path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_HEADER)
        for f in doc["findings"]:
            w.writerow([f["id"], f["title"], f["severity"].capitalize(), CONFIDENCE[f["confidence"]], f["area"],
                        f.get("effort", ""), location_text(f), STATUS[f["status"]],
                        f.get("client_priority") or PRIORITY[f["severity"]]])


def to_sarif(doc: dict, path: Path) -> int:
    rules, results, skipped = [], [], 0
    for f in doc["findings"]:
        if f["status"] in ("fixed", "wont-fix") or f.get("suppressed"):
            continue
        locs = [l for l in f.get("locations", []) if l.get("path")]
        if not locs:
            skipped += 1
            continue
        std = f.get("standards") or {}
        tags = ["security"] if f["area"] in SECURITY_AREAS else [f["area"].lower()]
        tags += [f"external/cwe/{c.lower()}" for c in std.get("cwe", [])]
        tags += [f"owasp-{o}" for o in std.get("owasp_top10_2025", [])]
        rules.append({
            "id": f["id"],
            "name": re.sub(r"[^A-Za-z0-9]+", "", f["title"].title())[:60] or f["id"],
            "shortDescription": {"text": f["title"]},
            "fullDescription": {"text": f.get("description") or f["title"]},
            "help": {"text": f.get("fix") or "See the audit report.", "markdown": f.get("fix") or "See the audit report."},
            "properties": {"tags": tags, "precision": "high" if f["confidence"] != "possible" else "medium",
                           "security-severity": str(std.get("cvss_4_score", SECURITY_SEVERITY[f["severity"]]))},
        })
        sarif_locs = []
        for l in locs:
            region = {}
            if l.get("line"):
                region = {"startLine": l["line"], **({"endLine": l["end_line"]} if l.get("end_line") else {})}
            pl = {"artifactLocation": {"uri": l["path"]}}
            if region:
                pl["region"] = region
            sarif_locs.append({"physicalLocation": pl})
        results.append({
            "ruleId": f["id"],
            "level": SARIF_LEVEL[f["severity"]],
            "message": {"text": f"{f['title']}. {f.get('impact', '')}".strip()},
            "locations": sarif_locs,
            "partialFingerprints": {"agentAuditFingerprint/v1": f.get("fingerprint") or fingerprint(f)},
            "properties": {"confidence": f["confidence"], "status": f["status"]},
        })
    sarif = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {"name": "agent-audit-skills", "informationUri": TOOL_URI,
                                "version": "1.2.0", "rules": rules}},
            "results": results,
            "properties": {"project": doc.get("project", {})},
        }],
    }
    path.write_text(json.dumps(sarif, indent=2, ensure_ascii=False), encoding="utf-8")
    return skipped


def from_csv(csv_path: Path) -> dict:
    sev_back = {s: s for s in SEVERITIES}
    conf_back = {v.lower(): k for k, v in CONFIDENCE.items()} | {"confirmed in code": "confirmed-code"}
    stat_back = {v.lower(): k for k, v in STATUS.items()}
    findings = []
    with csv_path.open(newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            locs = []
            for part in (r.get("location") or "").split(";"):
                m = re.match(r"\s*([^:()\s]+)(?::(\d+))?", part)
                if m and m.group(1) not in ("(project)", "-"):
                    locs.append({"path": m.group(1), **({"line": int(m.group(2))} if m.group(2) else {})})
            sev = re.sub(r"[^a-z]", "", (r.get("severity") or "").lower())
            findings.append({
                "id": r["id"], "title": r["title"], "severity": sev_back.get(sev, "medium"),
                "confidence": conf_back.get((r.get("confidence") or "").lower().split(" (")[0], "possible"),
                "area": (r.get("area") or r["id"].split("-")[0]).upper(), "effort": r.get("effort") or "M",
                "status": stat_back.get((r.get("status") or "open").lower(), "open"),
                "client_priority": r.get("client_priority") or None, "locations": locs,
            })
    for f in findings:
        if not f["client_priority"]:
            f.pop("client_priority")
    return {"schema_version": "1.0", "project": {"name": csv_path.parent.name},
            "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "findings": findings}


def merge_partials(out: Path) -> list[str]:
    """Merge OUTPUT_DIR/findings.*.json written by parallel sub-agents into findings.json.

    Duplicates (same fingerprint) are merged, keeping the higher severity and joining refs. A
    colliding ID with a different fingerprint is renumbered to the next free number for its prefix.
    Merged partials are moved to OUTPUT_DIR/partials/ so they are never merged twice.
    """
    jpath = out / "findings.json"
    doc = json.loads(jpath.read_text(encoding="utf-8")) if jpath.exists() else {
        "schema_version": "1.0", "project": {"name": out.parent.parent.name if out.parent.name == "audit" else out.name},
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "findings": []}
    notes = []
    partials = sorted(p for p in out.glob("findings.*.json") if p.name != "findings.json")
    by_fp = {f.get("fingerprint") or fingerprint(f): f for f in doc["findings"]}
    used = {f["id"] for f in doc["findings"]}
    for part in partials:
        pdoc = json.loads(part.read_text(encoding="utf-8"))
        doc["generated_by"] = sorted(set(doc.get("generated_by", [])) | set(pdoc.get("generated_by", [])))
        if not doc["project"].get("commit") and pdoc.get("project", {}).get("commit"):
            doc["project"] = pdoc["project"]
        for f in pdoc.get("findings", []):
            fp = f.get("fingerprint") or fingerprint(f)
            f["fingerprint"] = fp
            if fp in by_fp:
                keep = by_fp[fp]
                if SEVERITIES.index(f["severity"]) > SEVERITIES.index(keep["severity"]):
                    keep["severity"] = f["severity"]
                keep["refs"] = sorted(set(keep.get("refs", [])) | set(f.get("refs", [])) | ({f["id"]} - {keep["id"]}))
                notes.append(f"{f['id']} from {part.name} merged into {keep['id']} (same issue)")
                continue
            if f["id"] in used:
                prefix = f["id"].split("-")[0]
                n = 1 + max([int(i.split("-")[1]) for i in used if i.startswith(prefix + "-")] or [0])
                new_id = f"{prefix}-{n:03d}"
                notes.append(f"{f['id']} from {part.name} renumbered to {new_id}")
                f.setdefault("refs", []).append(f"was {f['id']} in {part.name}")
                f["id"] = new_id
            used.add(f["id"])
            by_fp[fp] = f
            doc["findings"].append(f)
        (out / "partials").mkdir(exist_ok=True)
        part.rename(out / "partials" / part.name)
    jpath.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    return notes


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    out = Path(sys.argv[1])
    jpath = out / "findings.json"
    if "--from-csv" in sys.argv:
        doc = from_csv(out / "findings.csv")
        jpath.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {jpath} ({len(doc['findings'])} findings)")
        return 0
    if "--merge" in sys.argv:
        for note in merge_partials(out):
            print(f"  · {note}")
    doc = json.loads(jpath.read_text(encoding="utf-8"))
    errs = validate(doc)
    if errs:
        print("\n".join(f"✗ {e}" for e in errs))
        return 1
    if "--check" in sys.argv:
        print(f"✓ {len(doc['findings'])} findings valid")
        return 0
    for f in doc["findings"]:
        f.setdefault("fingerprint", fingerprint(f))
    root = Path(sys.argv[sys.argv.index("--root") + 1]) if "--root" in sys.argv else Path(".")
    if "--reset-suppressed" in sys.argv:
        for note in reset_suppressed(doc):
            print(f"  · {note}")
    for note in apply_ignores(doc, root):
        print(f"  · {note}")
    jpath.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    to_csv(doc, out / "findings.csv")
    skipped = to_sarif(doc, out / "findings.sarif")
    print(f"✓ {len(doc['findings'])} findings → findings.csv, findings.sarif"
          + (f" ({skipped} project-wide findings without a file location are not in SARIF)" if skipped else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
