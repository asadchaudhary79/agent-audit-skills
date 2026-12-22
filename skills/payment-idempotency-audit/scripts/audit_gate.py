#!/usr/bin/env python3
"""Pass or fail a CI run from OUTPUT_DIR/findings.json, ignoring findings already in a baseline.

A gate answers one question: did this change add an open finding at or above a severity? Findings
that were already known (listed in a baseline file) and accepted risks (`.audit-ignore.yml`, applied
by findings_convert.py) do not fail the run.

Usage:
    python3 audit_gate.py <OUTPUT_DIR> [--fail-on high] [--baseline .audit-baseline.json]
                          [--summary <file to append a markdown summary to, e.g. $GITHUB_STEP_SUMMARY>]
    python3 audit_gate.py <OUTPUT_DIR> --write-baseline .audit-baseline.json

    --fail-on   critical | high | medium | low | info | none   (default: high)

Exit codes: 0 pass · 1 new blocking findings · 2 missing or invalid findings.json.

Matching a baseline entry: same fingerprint, or same area + first path + symbol when the finding names
a symbol (route, table, config key). Line numbers are never used, so moved code still matches.

Writes only the baseline file you name and the summary file. No network. Standard library only.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from findings_convert import SEV_ICON, fence, fingerprint, fix_parts, validate  # noqa: E402

SEVERITIES = ["info", "low", "medium", "high", "critical"]
# Same icons as findings-format.md, findings.md and findings.html.
ICON = {s: f"{SEV_ICON[s]} {s.capitalize()}" for s in SEV_ICON}
OPEN = {"open", "needs-verification"}


def arg(name: str, default: str | None = None) -> str | None:
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv and sys.argv.index(name) + 1 < len(sys.argv) else default


def first_loc(f: dict) -> dict:
    return (f.get("locations") or [{}])[0]


def keys(f: dict) -> set[str]:
    loc = first_loc(f)
    out = {"fp:" + (f.get("fingerprint") or fingerprint(f))}
    if loc.get("symbol"):
        out.add("sym:" + "|".join([f.get("area", ""), loc.get("path", ""), loc["symbol"]]))
    return out


def entry_keys(e: dict) -> set[str]:
    out = {"fp:" + e["fingerprint"]} if e.get("fingerprint") else set()
    if e.get("symbol"):
        out.add("sym:" + "|".join([e.get("area", ""), e.get("path", ""), e["symbol"]]))
    return out


def clean(text: str, limit: int = 120) -> str:
    """Finding text can come from untrusted code; keep it inert in markdown tables."""
    text = re.sub(r"\s+", " ", str(text)).strip()
    text = text.replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;").replace("@", "@\u200b")
    return text[:limit] + ("…" if len(text) > limit else "")


def where(f: dict) -> str:
    loc = first_loc(f)
    return clean(loc.get("path", "project-wide") + (f":{loc['line']}" if loc.get("line") else ""), 80)


def load(out: Path) -> dict:
    p = out / "findings.json"
    if not p.exists():
        sys.exit(print(f"✗ {p} not found") or 2)
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(print(f"✗ {p} is not valid JSON: {e}") or 2)
    errs = validate(doc)
    if errs:
        print("\n".join(f"✗ {e}" for e in errs[:20]))
        sys.exit(2)
    return doc


def write_baseline(doc: dict, path: Path) -> int:
    entries = []
    for f in doc["findings"]:
        if f.get("status") not in OPEN:
            continue
        loc = first_loc(f)
        entries.append({k: v for k, v in {
            "fingerprint": f.get("fingerprint") or fingerprint(f), "id": f["id"], "area": f.get("area"),
            "severity": f.get("severity"), "path": loc.get("path"), "symbol": loc.get("symbol"),
            "title": f.get("title")}.items() if v})
    path.write_text(json.dumps({"schema": "audit-baseline/1", "created": dt.date.today().isoformat(),
                                "findings": entries}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"✓ wrote {path} with {len(entries)} known findings. Commit it; the gate then fails only on new ones.")
    return 0


def gate(doc: dict, fail_on: str, baseline: list[dict]) -> dict:
    known = set().union(*(entry_keys(e) for e in baseline)) if baseline else set()
    floor = SEVERITIES.index(fail_on) if fail_on in SEVERITIES else len(SEVERITIES)
    res = {"blocking": [], "new_below": [], "baseline": [], "accepted": [], "closed": []}
    for f in doc["findings"]:
        status = f.get("status")
        if status == "accepted-risk":
            res["accepted"].append(f)
        elif status not in OPEN:
            res["closed"].append(f)
        elif keys(f) & known:
            res["baseline"].append(f)
        elif SEVERITIES.index(f["severity"]) >= floor:
            res["blocking"].append(f)
        else:
            res["new_below"].append(f)
    for k in res:
        res[k].sort(key=lambda f: (-SEVERITIES.index(f["severity"]), f["id"]))
    return res


def summary(res: dict, fail_on: str, baseline_path: str | None) -> str:
    n = len(res["blocking"])
    head = (f"### ❌ Agent Audit gate: {n} new finding{'s' if n != 1 else ''} at {fail_on} or above"
            if n else f"### ✅ Agent Audit gate passed (fail on: {fail_on})")
    lines = [head, "",
             f"New below threshold: **{len(res['new_below'])}** · Known (baseline): **{len(res['baseline'])}** · "
             f"Accepted risk: **{len(res['accepted'])}** · Fixed/closed: **{len(res['closed'])}**"
             + ("" if baseline_path else " · _no baseline file_"), ""]
    rows = res["blocking"] + res["new_below"]
    if rows:
        lines += ["| | ID | Severity | Where | Finding |", "|---|---|---|---|---|"]
        for f in rows[:50]:
            mark = "⛔" if f in res["blocking"] else "·"
            lines.append(f"| {mark} | {clean(f['id'], 12)} | {ICON[f['severity']]} | `{where(f)}` | {clean(f['title'])} |")
        if len(rows) > 50:
            lines.append(f"\n…and {len(rows) - 50} more in findings.json.")
    if res["blocking"]:
        lines += ["", "#### How to fix the blocking findings", ""]
        for f in res["blocking"][:10]:
            lines += fix_details(f)
        lines.append("Every finding, with its current and fixed code, is in **findings.html** in the report artifact.")
    return "\n".join(lines) + "\n"


def fix_details(f: dict) -> list[str]:
    """A collapsed block per blocking finding: what is wrong, current vs fixed code, how to verify."""
    p = fix_parts(f)
    out = ["<details>", f"<summary><strong>{clean(f['id'], 12)}</strong> · {clean(f['title'])} · <code>{where(f)}</code></summary>", ""]
    for key, label in (("what", "What is wrong"), ("impact", "Impact"), ("fix", "Fix")):
        if p[key]:
            out += [f"**{label}.** {clean(p[key], 600)}", ""]
    if p["before"]:
        out += ["**Current code**", "", fence(p["before"][:1500], clean(p["lang"], 12)), ""]
    if p["after"]:
        out += ["**Fixed code**", "", fence(p["after"][:1500], clean(p["lang"], 12)), ""]
    if p["dont"]:
        out += ["**Don't:** " + "; ".join(clean(x, 160) for x in p["dont"][:3]), ""]
    if p["verify"]:
        out += [f"**Verify:** {clean(p['verify'], 400)}", ""]
    return out + ["</details>", ""]


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    doc = load(Path(sys.argv[1]))
    if "--write-baseline" in sys.argv:
        target = arg("--write-baseline")
        if not target:
            print("✗ --write-baseline needs a file path")
            return 2
        return write_baseline(doc, Path(target))
    fail_on = (arg("--fail-on", "high") or "high").lower()
    if fail_on not in SEVERITIES + ["none"]:
        print(f"✗ --fail-on must be one of {SEVERITIES + ['none']}")
        return 2
    bpath = arg("--baseline")
    baseline: list[dict] = []
    if bpath and Path(bpath).exists():
        try:
            baseline = json.loads(Path(bpath).read_text(encoding="utf-8")).get("findings", [])
        except (json.JSONDecodeError, AttributeError) as e:
            print(f"✗ baseline {bpath} is not valid: {e}")
            return 2
    elif bpath:
        print(f"  · baseline {bpath} not found — every open finding counts as new")
        bpath = None
    res = gate(doc, fail_on, baseline)
    text = summary(res, fail_on, bpath)
    print(text)
    target = arg("--summary")
    if target:
        with open(target, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 1 if res["blocking"] else 0


if __name__ == "__main__":
    sys.exit(main())
