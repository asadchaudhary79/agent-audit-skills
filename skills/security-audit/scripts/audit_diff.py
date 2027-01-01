#!/usr/bin/env python3
"""Compare two audits, and list what changed in the code since the last one (incremental re-audit).

Two modes:

  1. Scope a re-audit (before auditing):
       python3 audit_diff.py --changed-since <OLD_OUTPUT_DIR> [--root .]
     Reads the commit recorded in the old findings.json / recon.json and prints the files changed
     since then (git diff + uncommitted), plus the old open findings whose files changed. Audit those
     files fully; re-verify the other old findings with verify_findings.py instead of re-reading
     the whole repository. Also lists the findings the old audit rejected as false positives: those
     whose code is unchanged (do not raise again) and those to recheck because a file changed or
     a new file calls the code.

  2. Report progress (after auditing):
       python3 audit_diff.py <OLD_OUTPUT_DIR> <NEW_OUTPUT_DIR> [--root .]
     Matches findings by fingerprint (fallback: id + first path) and writes
     NEW_OUTPUT_DIR/audit-diff.md and audit-diff.json with Fixed / Still open / New / Regressed /
     Accepted, and counts by severity. Rejections whose code is unchanged are copied into the new
     findings.json, so the audit after this one still knows about them.

Writes only audit-diff.md, audit-diff.json and `rejected` in the new findings.json. No network.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from findings_convert import code_hash, find_callers, fingerprint, rejected_paths, validate_rejected  # noqa: E402

SEV = ["critical", "high", "medium", "low", "info"]
OPEN = {"open", "needs-verification"}


def load(d: Path) -> dict:
    return json.loads((d / "findings.json").read_text(encoding="utf-8"))


def key(f: dict) -> str:
    return f.get("fingerprint") or fingerprint(f)


def git(root: Path, *args: str) -> str:
    p = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return p.stdout.rstrip("\n")  # keep leading spaces: porcelain status columns depend on them


def split_rejected(doc: dict, root: Path) -> tuple[list[dict], list[tuple[dict, list[str]]]]:
    """Old rejections that still hold, and those to recheck with what changed or could not be checked."""
    holds, recheck = [], []
    if validate_rejected(doc):
        print("The old audit's `rejected` list is not valid; ignoring it.")
        return holds, recheck
    now = find_callers(root, {s for r in doc.get("rejected", []) for s in r.get("callers_of", [])})
    for r in doc.get("rejected", []):
        hashes = r.get("code_hashes") or {}
        stale = [p for p in rejected_paths(r) if not hashes.get(p) or hashes[p] != code_hash(root, p)]
        for s in r.get("callers_of", []):
            before = (r.get("callers") or {}).get(s)
            if not before:
                stale.append(f"callers of {s} unknown")
                continue
            for p, h in now[s].items():
                if p not in before:
                    stale.append(f"new caller of {s}: {p}")
                elif before[p] != h and p not in stale:
                    stale.append(p)
        if stale:
            recheck.append((r, stale))
        else:
            holds.append(r)
    return holds, recheck


def print_rejected(doc: dict, root: Path) -> None:
    holds, recheck = split_rejected(doc, root)
    if holds:
        print(f"{len(holds)} earlier false positives still hold (code unchanged, do not raise again):")
        for r in holds:
            print(f"  = {r['title']} ({r['locations'][0]['path']}): {r['reason']}")
        print()
    if recheck:
        print(f"{len(recheck)} earlier false positives need a recheck (the code behind the rejection or its callers changed):")
        for r, stale in recheck:
            print(f"  ? {r['title']} ({r['locations'][0]['path']}): {r['reason']} [changed: {', '.join(stale)}]")
        print()


def changed_since(old: Path, root: Path) -> int:
    doc = load(old) if (old / "findings.json").exists() else {"findings": []}
    print_rejected(doc, root)
    commit = None
    for name in ("findings.json", "recon.json"):
        p = old / name
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            commit = (data.get("project") or {}).get("commit") or (data.get("git") or {}).get("commit")
            if commit:
                break
    if not commit:
        print("No commit recorded in the old audit; run a full audit instead.")
        return 1
    if not git(root, "cat-file", "-t", commit):
        print(f"Commit {commit} from the old audit is not in this repository; run a full audit instead.")
        return 1
    files = set(git(root, "diff", "--name-only", f"{commit}..HEAD").splitlines())
    files |= {l[3:] for l in git(root, "status", "--porcelain", "--untracked-files=all").splitlines() if l}
    try:  # never count the audit reports themselves as code changes
        reports = old.resolve().parent.relative_to(root.resolve()).as_posix() + "/"
    except ValueError:
        reports = None
    files = {f for f in files if f and not (reports and f.startswith(reports))}
    touched = [f for f in doc["findings"] if f.get("status") in OPEN
               and any(l.get("path") in files for l in f.get("locations", []))]
    print(f"Old audit commit: {commit} → HEAD {git(root, 'rev-parse', '--short', 'HEAD').strip()}")
    print(f"{len(files)} files changed since then:")
    for f in sorted(files):
        print(f"  {f}")
    print(f"\n{len(touched)} open findings are in changed files (re-check these first):")
    for f in touched:
        print(f"  {f['id']} [{f['severity']}] {f['title']}")
    others = [f for f in doc["findings"] if f.get("status") in OPEN and f not in touched]
    print(f"\n{len(others)} other open findings: re-verify with verify_findings.py (code unchanged).")
    return 0


def carry_rejected(old: dict, new: dict, new_dir: Path, root: Path) -> int:
    """Copy rejections that still hold into the new findings.json, unless the new audit decided otherwise."""
    decided = {key(x) for x in new["findings"] + new.get("rejected", [])}
    carried = [r for r in split_rejected(old, root)[0] if key(r) not in decided]
    if carried:
        new["rejected"] = new.get("rejected", []) + carried
        (new_dir / "findings.json").write_text(json.dumps(new, indent=2, ensure_ascii=False), encoding="utf-8")
    return len(carried)


def compare(old_dir: Path, new_dir: Path, root: Path) -> int:
    old, new = load(old_dir), load(new_dir)
    old_by = {key(f): f for f in old["findings"]}
    new_by = {key(f): f for f in new["findings"]}
    rows = {"fixed": [], "still_open": [], "new": [], "regressed": [], "accepted": []}
    for k, f in new_by.items():
        prev = old_by.get(k)
        st = f.get("status")
        if st == "accepted-risk":
            rows["accepted"].append(f)
        elif prev is None:
            if st in OPEN:
                rows["new"].append(f)
        elif prev.get("status") == "fixed" and st in OPEN:
            rows["regressed"].append(f)
        elif st in OPEN:
            rows["still_open"].append(f)
        elif st == "fixed" and prev.get("status") in OPEN:
            rows["fixed"].append(f)
    for k, f in old_by.items():
        if k not in new_by and f.get("status") in OPEN:
            rows["fixed"].append(f)

    def counts(items):
        return {s: sum(1 for f in items if f.get("severity") == s) for s in SEV}

    summary = {k: {"total": len(v), "by_severity": counts(v)} for k, v in rows.items()}
    out = {"old": {"dir": str(old_dir), "commit": (old.get("project") or {}).get("commit")},
           "new": {"dir": str(new_dir), "commit": (new.get("project") or {}).get("commit")},
           "summary": summary,
           "items": {k: [{"id": f["id"], "title": f["title"], "severity": f["severity"]} for f in v] for k, v in rows.items()}}
    (new_dir / "audit-diff.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    label = {"fixed": "✅ Fixed", "still_open": "⏳ Still open", "new": "🆕 New", "regressed": "↩️ Regressed",
             "accepted": "🤝 Accepted risk"}
    md = [f"# Audit progress: {old_dir.name} → {new_dir.name}", "",
          f"Commits: `{out['old']['commit']}` → `{out['new']['commit']}`", "",
          "| Status | Total | Critical | High | Medium | Low | Info |", "|---|---|---|---|---|---|---|"]
    for k in ("fixed", "still_open", "new", "regressed", "accepted"):
        c = summary[k]["by_severity"]
        md.append(f"| {label[k]} | {summary[k]['total']} | {c['critical']} | {c['high']} | {c['medium']} | {c['low']} | {c['info']} |")
    for k in ("regressed", "new", "still_open", "fixed", "accepted"):
        if rows[k]:
            md += ["", f"## {label[k]}", ""]
            md += [f"- **{f['id']}** [{f['severity']}] {f['title']}" for f in sorted(rows[k], key=lambda x: SEV.index(x.get('severity', 'info')))]
    (new_dir / "audit-diff.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[4:4 + 7]))
    carried = carry_rejected(old, new, new_dir, root)
    if carried:
        print(f"\n{carried} earlier false positives still hold and were carried over.")
    print(f"\n→ {new_dir / 'audit-diff.md'}")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    root = Path(".")
    if "--root" in args[:-1]:
        i = args.index("--root")
        root = Path(args[i + 1])
        del args[i:i + 2]
    if args[:1] == ["--changed-since"] and len(args) == 2:
        return changed_since(Path(args[1]), root)
    if len(args) != 2:
        print(__doc__)
        return 2
    return compare(Path(args[0]), Path(args[1]), root)


if __name__ == "__main__":
    sys.exit(main())
