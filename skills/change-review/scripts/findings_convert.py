#!/usr/bin/env python3
"""Validate OUTPUT_DIR/findings.json and generate findings.csv and findings.sarif from it.

findings.json is the single source of truth for an audit (schema: findings.schema.json). This script:
  * checks required fields and allowed values (no third-party packages needed);
  * adds a stable `fingerprint` to findings that have none (used to compare audits over time);
  * stores a hash of the code behind each `rejected` entry, so the next audit knows when to recheck it;
  * writes findings.csv (for spreadsheets / Jira import), findings.sarif (SARIF 2.1.0 for
    GitHub code scanning, with the fix and code in each rule's help) and findings.html (one offline
    page a developer can open: every finding with its current and fixed code, do/don't rules and
    how to verify the fix).

Usage:
    python3 findings_convert.py <OUTPUT_DIR>              # json -> csv + sarif + html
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
import html
import json
import os
import re
import subprocess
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
TOOL_VERSION = "1.7.0"
SEV_ICON = {"critical": "🔴", "high": "🔴", "medium": "🟠", "low": "🟢", "info": "ℹ️"}


def fingerprint(f: dict) -> str:
    """Stable across re-audits: area + first path + symbol + normalised title words (no line numbers)."""
    loc = (f.get("locations") or [{}])[0]
    words = " ".join(sorted(set(re.findall(r"[a-z0-9]{3,}", f.get("title", "").lower()))))
    raw = "|".join([f.get("area", ""), loc.get("path", ""), loc.get("symbol", ""), words])
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def rejected_paths(r: dict) -> list[str]:
    """Every file a rejection depends on: where the problem seemed to be, and the controls that block it."""
    return sorted({l["path"] for l in (r.get("locations") or []) + (r.get("controls") or [])})


def code_hash(root: Path, rel: str) -> str | None:
    """SHA-256 of a repository file (line endings normalised). None if missing, outside root or an env file."""
    p = (root / rel).resolve()
    if not p.is_relative_to(root.resolve()) or not p.is_file() or p.name.startswith(".env"):
        return None
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


NOT_CODE = (".md", ".mdx", ".txt", ".json", ".csv", ".sarif", ".lock", ".map")
SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", ".next", ".venv", "venv", "__pycache__"}


def repo_files(root: Path) -> list[str]:
    """Code files in the repository, new uncommitted ones included, without ignored files and audit reports."""
    try:
        p = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                           cwd=root, capture_output=True)
        names = p.stdout.decode("utf-8", "replace").split("\0") if p.returncode == 0 else None
    except OSError:
        names = None
    if names is None:  # not a git repository
        names = []
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            names += [(Path(base) / f).relative_to(root).as_posix() for f in files]
    reports: dict[Path, bool] = {}

    def in_report(rel: str) -> bool:
        for d in list(Path(rel).parents)[:-1]:
            if d not in reports:
                reports[d] = (root / d / "findings.json").is_file()
            if reports[d]:
                return True
        return False

    return sorted({n for n in names if n and not n.lower().endswith(NOT_CODE) and not in_report(n)})


def find_callers(root: Path, symbols: set[str]) -> dict[str, dict[str, str]]:
    """{symbol: {path: hash}} for every code file that mentions the symbol as a whole word."""
    found: dict[str, dict[str, str]] = {s: {} for s in symbols}
    if not symbols:
        return found
    rx = {s: re.compile(r"(?<![\w$])" + re.escape(s) + r"(?![\w$])") for s in symbols}
    for rel in repo_files(root):
        h = code_hash(root, rel)  # None for env files and links that leave the repository
        if not h:
            continue
        text = (root / rel).read_text(encoding="utf-8", errors="ignore")
        for s, r in rx.items():
            if r.search(text):
                found[s][rel] = h
    return found


def stamp_rejected(doc: dict, root: Path) -> list[str]:
    """Fill in fingerprints and code hashes. Existing hashes are kept: they date from the rejection."""
    notes = []
    todo = {s for r in doc.get("rejected", []) for s in r.get("callers_of", []) if s not in r.get("callers", {})}
    found = find_callers(root, todo)
    for r in doc.get("rejected", []):
        r.setdefault("fingerprint", fingerprint(r))
        for s in r.get("callers_of", []):
            callers = r.setdefault("callers", {})
            if s not in callers:
                if found[s]:
                    callers[s] = found[s]
                else:
                    notes.append(f"rejected '{r['title']}': '{s}' is not in any code file, so the next audit rechecks it")
        hashes = r.setdefault("code_hashes", {})
        for rel in rejected_paths(r):
            if rel not in hashes:
                h = code_hash(root, rel)
                if h:
                    hashes[rel] = h
                else:
                    notes.append(f"rejected '{r['title']}': {rel} cannot be hashed, so the next audit rechecks it")
    return notes


def validate_rejected(doc: dict) -> list[str]:
    errs = []
    entries = doc.get("rejected", [])
    if not isinstance(entries, list):
        return ["rejected: must be a list"]
    for i, r in enumerate(entries):
        if not isinstance(r, dict):
            errs.append(f"rejected #{i}: must be an object")
            continue
        tag = f"rejected '{r.get('title', f'#{i}')}'"
        for key in ("title", "reason"):
            if not isinstance(r.get(key), str) or not r[key].strip():
                errs.append(f"{tag}: missing '{key}'")
        if r.get("area") not in AREAS:
            errs.append(f"{tag}: area must be one of {sorted(AREAS)}")
        if not isinstance(r.get("code_hashes", {}), dict):
            errs.append(f"{tag}: code_hashes must be an object")
        names = r.get("callers_of", [])
        if not isinstance(names, list) or not all(isinstance(s, str) and s.strip() for s in names):
            errs.append(f"{tag}: callers_of must be a list of function names")
        callers = r.get("callers", {})
        if not isinstance(callers, dict) or not all(isinstance(v, dict) for v in callers.values()):
            errs.append(f"{tag}: callers must be an object of path to hash")
        for key in ("locations", "controls"):
            items = r.get(key)
            if not isinstance(items, list) or not items:
                errs.append(f"{tag}: '{key}' needs at least one file")
                continue
            for loc in items:
                path = loc.get("path") if isinstance(loc, dict) else None
                if not isinstance(path, str) or not path:
                    errs.append(f"{tag}: every entry in '{key}' needs a 'path'")
                elif path.startswith("/") or re.match(r"^[A-Za-z]:", path) or ".." in re.split(r"[\\/]", path):
                    errs.append(f"{tag}: path must be relative to the repo root ({path})")
    return errs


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
        fx = f.get("fix_example")
        if fx is not None and (not isinstance(fx, dict) or not isinstance(fx.get("after"), str)):
            errs.append(f"{tag}: fix_example must be an object with an 'after' string")
        g = f.get("guidance")
        if g is not None and (not isinstance(g, dict) or any(
                not isinstance(g.get(k, []), list) or not all(isinstance(x, str) for x in g.get(k, [])) for k in ("do", "dont"))):
            errs.append(f"{tag}: guidance.do and guidance.dont must be lists of strings")
        cvss = (f.get("standards") or {}).get("cvss_4_vector")
        if cvss and not cvss.startswith("CVSS:4.0/"):
            errs.append(f"{tag}: cvss_4_vector must start with CVSS:4.0/")
    return errs + validate_rejected(doc)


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


def fence(code: str, lang: str = "") -> str:
    """A markdown code fence longer than any backtick run inside the code, so the code can't close it."""
    ticks = "`" * max(3, 1 + max((len(m) for m in re.findall(r"`+", code)), default=0))
    return f"{ticks}{lang}\n{code.rstrip()}\n{ticks}"


def fix_parts(f: dict) -> dict:
    """The developer-facing explanation of a finding, with empty parts left out."""
    fx = f.get("fix_example") or {}
    g = f.get("guidance") or {}
    loc = (f.get("locations") or [{}])[0]
    return {
        "what": f.get("description") or "", "trigger": f.get("trigger") or "", "impact": f.get("impact") or "",
        "fix": f.get("fix") or "", "lang": fx.get("language") or "",
        "before": fx.get("before") or (f.get("evidence") or {}).get("snippet") or "", "after": fx.get("after") or "",
        "why": fx.get("why") or "", "do": g.get("do") or [], "dont": g.get("dont") or [],
        "verify": f.get("verify_fix") or "",
        "where": loc.get("path", "") + (f":{loc['line']}" if loc.get("line") else ""),
    }


def help_markdown(f: dict) -> str:
    """SARIF rule help: what GitHub code scanning shows under 'Show more' for an alert."""
    p, out = fix_parts(f), []
    if p["what"]:
        out += ["**What is wrong.** " + p["what"]]
    if p["trigger"]:
        out += ["**How it is triggered.** " + p["trigger"]]
    if p["impact"]:
        out += ["**Impact.** " + p["impact"]]
    if p["before"]:
        out += [f"**Current code**" + (f" (`{p['where']}`)" if p["where"] else ""), fence(p["before"], p["lang"])]
    if p["after"]:
        out += ["**Fixed code**", fence(p["after"], p["lang"])]
    if p["fix"]:
        out += ["**Fix.** " + p["fix"]]
    if p["why"]:
        out += ["**Why this fix works.** " + p["why"]]
    if p["do"]:
        out += ["**Do**\n" + "\n".join(f"- {x}" for x in p["do"])]
    if p["dont"]:
        out += ["**Don't**\n" + "\n".join(f"- {x}" for x in p["dont"])]
    if p["verify"]:
        out += ["**How to verify the fix.** " + p["verify"]]
    std = f.get("standards") or {}
    refs = [f"[{c}](https://cwe.mitre.org/data/definitions/{c.split('-')[1]}.html)" for c in std.get("cwe", [])]
    refs += std.get("owasp_top10_2025", [])
    if refs:
        out += ["**References.** " + " · ".join(refs)]
    return "\n\n".join(out) or "See the audit report."


def help_text(f: dict) -> str:
    p = fix_parts(f)
    parts = [p["what"], ("Fix: " + p["fix"]) if p["fix"] else "", ("Verify: " + p["verify"]) if p["verify"] else ""]
    return " ".join(x for x in parts if x) or "See the audit report."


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
            "help": {"text": help_text(f), "markdown": help_markdown(f)},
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
                                "version": TOOL_VERSION, "rules": rules}},
            "results": results,
            "properties": {"project": doc.get("project", {})},
        }],
    }
    path.write_text(json.dumps(sarif, indent=2, ensure_ascii=False), encoding="utf-8")
    return skipped


HTML_CSS = """
:root{--ink:#0f0f1a;--ink2:#4a4a5a;--ink3:#737384;--line:#e4e4ec;--bg:#f7f7fb;--blue:#4f46e5;--red:#c8322b;--redt:#fbe8e7;
--org:#c2501a;--orgt:#fdeadf;--amb:#b26a00;--ambt:#fdf2de;--grn:#138a4b;--grnt:#e5f5ec;--dark:#0f0f17}
*{box-sizing:border-box}body{margin:0;font:15px/1.6 system-ui,-apple-system,'Segoe UI',sans-serif;color:var(--ink);background:var(--bg)}
code,pre{font-family:ui-monospace,Menlo,Consolas,monospace}a{color:var(--blue)}
header{background:var(--dark);color:#e8e8f0;padding:28px 24px}header .in,main{max-width:1080px;margin:0 auto}
header h1{margin:0;font-size:26px;letter-spacing:-.02em}header p{margin:6px 0 0;color:#b4b4c6;font-size:14px}
main{padding:24px}.cards{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:18px}
.card{background:#fff;border:1px solid var(--line);padding:14px 16px}.card b{display:block;font-size:28px;line-height:1.1}
.card span{font-size:13px;color:var(--ink2)}.card.critical b{color:var(--red)}.card.high b{color:var(--org)}
.card.medium b{color:var(--amb)}.card.low b{color:var(--grn)}.card.info b{color:var(--ink3)}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 16px}
.bar button{border:1px solid #c9c9d6;background:#fff;padding:6px 12px;font:inherit;font-size:13.5px;cursor:pointer}
.bar button.on{background:var(--blue);border-color:var(--blue);color:#fff}
.bar input{flex:1;min-width:200px;border:1px solid #c9c9d6;padding:7px 10px;font:inherit;font-size:14px}
details{background:#fff;border:1px solid var(--line);border-left:4px solid var(--ink3);margin-bottom:10px}
details.critical,details.high{border-left-color:var(--red)}details.medium{border-left-color:var(--amb)}details.low{border-left-color:var(--grn)}
summary{list-style:none;cursor:pointer;padding:14px 18px;display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:baseline}
summary::-webkit-details-marker{display:none}summary .id{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13px;color:var(--ink3)}
summary .t{font-weight:600}summary .loc{grid-column:2;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px;color:var(--blue);word-break:break-all}
.sev{font-size:12px;font-weight:600;padding:2px 8px;white-space:nowrap}.sev.critical{background:var(--redt);color:var(--red)}
.sev.high{background:var(--orgt);color:var(--org)}.sev.medium{background:var(--ambt);color:var(--amb)}.sev.low{background:var(--grnt);color:var(--grn)}
.sev.info{background:var(--bg);color:var(--ink3)}.body{padding:4px 18px 18px;border-top:1px solid var(--line)}
.meta{display:flex;flex-wrap:wrap;gap:6px;margin:14px 0}.meta span{font-size:12.5px;border:1px solid var(--line);background:var(--bg);padding:2px 8px}
h4{margin:16px 0 4px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--ink3)}.body p{margin:0}
.code{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}.code>div{min-width:0;border:1px solid var(--line)}
.code .h{font-size:12.5px;font-weight:600;padding:6px 10px;border-bottom:1px solid var(--line)}.code .bad .h{background:var(--redt);color:var(--red)}
.code .good .h{background:var(--grnt);color:var(--grn)}pre{margin:0;padding:12px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:12.5px;line-height:1.6;background:#fcfcfd}
.rules{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}.rules>div{border:1px solid var(--line);padding:10px 14px}
.rules ul{margin:4px 0 0;padding-left:18px}.rules .do h4{color:var(--grn);margin-top:0}.rules .dont h4{color:var(--red);margin-top:0}
.verify{margin-top:14px;background:#eef0ff;border:1px solid #d9dcff;padding:10px 14px}.verify h4{margin:0 0 2px;color:var(--blue)}
.empty{color:var(--ink3);text-align:center;padding:30px}footer{max-width:1080px;margin:0 auto;padding:0 24px 32px;color:var(--ink3);font-size:13px}
@media(max-width:760px){.cards{grid-template-columns:repeat(2,1fr)}.code,.rules{grid-template-columns:1fr}summary{grid-template-columns:1fr}summary .loc{grid-column:1}summary .sev{justify-self:start}}
@media print{.bar{display:none}details{break-inside:avoid}details:not([open]) .body{display:block}body{background:#fff}}
"""

HTML_JS = """
const items=[...document.querySelectorAll('details')],btns=[...document.querySelectorAll('[data-sev]')],q=document.getElementById('q');
let sev='all';const apply=()=>{const t=q.value.toLowerCase();let n=0;items.forEach(d=>{const ok=(sev==='all'||d.dataset.sev===sev)&&d.textContent.toLowerCase().includes(t);d.hidden=!ok;if(ok)n++});document.getElementById('none').hidden=n>0};
btns.forEach(b=>b.addEventListener('click',()=>{sev=b.dataset.sev;btns.forEach(x=>x.classList.toggle('on',x===b));apply()}));q.addEventListener('input',apply);
document.getElementById('all').addEventListener('click',e=>{const open=e.target.dataset.open!=='1';items.forEach(d=>d.open=open);e.target.dataset.open=open?'1':'0';e.target.textContent=open?'Collapse all':'Expand all'});
"""


def to_html(doc: dict, path: Path) -> None:
    """One self-contained page (no network, no external files) for developers fixing the findings."""
    e = lambda x: html.escape(str(x), quote=True)  # noqa: E731 — every value from findings.json is escaped
    findings = sorted(doc["findings"], key=lambda f: (-SEVERITIES.index(f["severity"]), f["id"]))
    proj = doc.get("project") or {}
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in SEVERITIES}
    cards = "".join(f'<div class="card {s}"><b>{counts[s]}</b><span>{SEV_ICON[s]} {s.capitalize()}</span></div>'
                    for s in reversed(SEVERITIES))
    btns = '<button class="on" data-sev="all">All ' + str(len(findings)) + "</button>" + "".join(
        f'<button data-sev="{s}">{s.capitalize()} {counts[s]}</button>' for s in reversed(SEVERITIES) if counts[s])
    rows = []
    for f in findings:
        p = fix_parts(f)
        std = f.get("standards") or {}
        meta = [CONFIDENCE[f["confidence"]], "Effort " + f["effort"] if f.get("effort") else "", STATUS[f["status"]],
                *std.get("cwe", []), *std.get("owasp_top10_2025", []),
                ("Verified" if (f.get("verification") or {}).get("status") == "verified" else "")]
        body = ['<div class="meta">' + "".join(f"<span>{e(m)}</span>" for m in meta if m) + "</div>"]
        for key, label in (("what", "What is wrong"), ("trigger", "How it is triggered"), ("impact", "Impact")):
            if p[key]:
                body.append(f"<h4>{label}</h4><p>{e(p[key])}</p>")
        if p["before"] or p["after"]:
            code = '<div class="code">'
            if p["before"]:
                code += f'<div class="bad"><div class="h">❌ Current code{(" · " + e(p["where"])) if p["where"] else ""}</div><pre><code>{e(p["before"])}</code></pre></div>'
            if p["after"]:
                code += f'<div class="good"><div class="h">✅ Fixed code</div><pre><code>{e(p["after"])}</code></pre></div>'
            body.append(code + "</div>")
        if p["fix"]:
            body.append(f"<h4>How to fix</h4><p>{e(p['fix'])}</p>")
        if p["why"]:
            body.append(f"<h4>Why this fix works</h4><p>{e(p['why'])}</p>")
        if p["do"] or p["dont"]:
            body.append('<div class="rules">'
                        + (f'<div class="do"><h4>✅ Do</h4><ul>{"".join(f"<li>{e(x)}</li>" for x in p["do"])}</ul></div>' if p["do"] else "")
                        + (f'<div class="dont"><h4>❌ Don\'t</h4><ul>{"".join(f"<li>{e(x)}</li>" for x in p["dont"])}</ul></div>' if p["dont"] else "")
                        + "</div>")
        if p["verify"]:
            body.append(f'<div class="verify"><h4>How to verify the fix</h4><p>{e(p["verify"])}</p></div>')
        ref = f.get("refutation") or {}
        if ref.get("checked"):
            body.append("<h4>Checked before reporting</h4><p>" + e(", ".join(ref["checked"]))
                        + (f" → {e(ref['result'])}" if ref.get("result") else "") + "</p>")
        if f.get("suppressed"):
            body.append(f"<h4>Accepted risk</h4><p>{e(f['suppressed'].get('reason', ''))}</p>")
        is_open = " open" if f["severity"] in ("critical", "high") and f["status"] in ("open", "needs-verification") else ""
        rows.append(f'<details class="{f["severity"]}" data-sev="{f["severity"]}"{is_open}><summary>'
                    f'<span class="id">{e(f["id"])}</span><span class="t">{e(f["title"])}</span>'
                    f'<span class="sev {f["severity"]}">{SEV_ICON[f["severity"]]} {f["severity"].capitalize()}</span>'
                    f'<span class="loc">{e(location_text(f))}</span></summary><div class="body">{"".join(body)}</div></details>')
    title = f"Audit findings: {proj.get('name') or 'project'}"
    sub = " · ".join(x for x in [f"commit {proj['commit']}" if proj.get("commit") else "",
                                 proj.get("branch", ""), doc.get("generated_at", "")[:10],
                                 f"{len(findings)} findings"] if x)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>{e(title)}</title><style>{HTML_CSS}</style></head><body>
<header><div class="in"><h1>{e(title)}</h1><p>{e(sub)}</p></div></header>
<main><div class="cards">{cards}</div>
<div class="bar">{btns}<input id="q" type="search" placeholder="Search title, file or rule" aria-label="Search findings"><button id="all">Expand all</button></div>
{"".join(rows)}<p class="empty" id="none" hidden>No findings match.</p></main>
<footer>Generated from findings.json by findings_convert.py ({e(TOOL_URI)}). Read-only report; nothing in your project was changed.</footer>
<script>{HTML_JS}</script></body></html>"""
    path.write_text(page, encoding="utf-8")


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
    rejected = {r.get("fingerprint") or fingerprint(r): r for r in doc.get("rejected", [])}
    for part in partials:
        pdoc = json.loads(part.read_text(encoding="utf-8"))
        doc["generated_by"] = sorted(set(doc.get("generated_by", [])) | set(pdoc.get("generated_by", [])))
        if not doc["project"].get("commit") and pdoc.get("project", {}).get("commit"):
            doc["project"] = pdoc["project"]
        for r in pdoc.get("rejected", []):
            rejected.setdefault(r.get("fingerprint") or fingerprint(r), r)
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
    if rejected:  # an issue one sub-agent reported wins over another's rejection
        doc["rejected"] = [r for fp, r in rejected.items() if fp not in by_fp]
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
    for note in stamp_rejected(doc, root):
        print(f"  · {note}")
    for note in apply_ignores(doc, root):
        print(f"  · {note}")
    jpath.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    to_csv(doc, out / "findings.csv")
    skipped = to_sarif(doc, out / "findings.sarif")
    to_html(doc, out / "findings.html")
    print(f"✓ {len(doc['findings'])} findings → findings.csv, findings.sarif, findings.html"
          + (f" ({skipped} project-wide findings without a file location are not in SARIF)" if skipped else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
