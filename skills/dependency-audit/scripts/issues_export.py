#!/usr/bin/env python3
"""Turn OUTPUT_DIR/findings.json into GitHub issues: one issue per open finding, ready to assign.

Default (offline, read-only): writes a preview to OUTPUT_DIR/issues/
  issues.json      title, labels and body of every issue that would be created
  <ID>.md          the body of each issue, to read or paste by hand
Nothing is sent anywhere.

With --create (needs the GitHub CLI `gh`, logged in, and the user's OK): creates the issues in --repo.
Each body carries a hidden fingerprint, so a later run skips findings that already have an issue
(open or closed) instead of opening duplicates. Missing labels are created.

Usage:
    python3 issues_export.py <OUTPUT_DIR> [--repo owner/name] [--ref <commit or branch>]
                             [--min-severity medium] [--max 50] [--label audit]
    python3 issues_export.py <OUTPUT_DIR> --create --repo owner/name [same options]

    --min-severity  critical | high | medium | low | info   (default: medium)
    --max           at most this many issues per run, most severe first (default: 50)
    --ref           commit or branch for code links (default: project.commit, else the default branch)
    --label         label added to every issue (default: audit); severity:* and area:* are added too

Only findings with status open or needs-verification are exported; accepted risks are skipped.
Anything that looks like a secret is replaced with [redacted] before it is written or sent.
Writes only inside OUTPUT_DIR/issues. Standard library only. Network only through `gh` with --create.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from findings_convert import CONFIDENCE, SEV_ICON, fingerprint, help_markdown, location_text, validate  # noqa: E402
from verify_findings import SECRET_PATTERNS  # noqa: E402

SEVERITIES = ["info", "low", "medium", "high", "critical"]
OPEN = {"open", "needs-verification"}
MARKER = "aas-fingerprint"
MARKER_RE = re.compile(MARKER + r":\s*([0-9a-f]{8,64})")
LABEL_COLORS = {"critical": "B60205", "high": "D93F0B", "medium": "FBCA04", "low": "0E8A16", "info": "C5DEF5"}


def arg(name: str, default: str | None = None) -> str | None:
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


def redact(text: str) -> str:
    for rx, _name in SECRET_PATTERNS:
        text = re.sub(rx, "[redacted]", text)
    return text


def code_link(loc: dict, repo: str | None, ref: str | None) -> str:
    where = loc["path"] + (f":{loc['line']}" if loc.get("line") else "")
    if not repo:
        return f"`{where}`"
    anchor = f"#L{loc['line']}" if loc.get("line") else ""
    return f"[`{where}`](https://github.com/{repo}/blob/{ref or 'HEAD'}/{loc['path']}{anchor})"


def build_issue(f: dict, doc: dict, repo: str | None, ref: str | None, base_label: str) -> dict:
    fp = f.get("fingerprint") or fingerprint(f)
    sev = f["severity"]
    head = [f"**Severity:** {SEV_ICON[sev]} {sev.capitalize()} · **Confidence:** {CONFIDENCE[f['confidence']]}"
            f" · **Area:** {f['area']}" + (f" · **Effort:** {f['effort']}" if f.get("effort") else "")
            + f" · **Finding:** {f['id']}"]
    locs = f.get("locations") or []
    if locs:
        head.append("**Where:** " + ", ".join(code_link(loc, repo, ref) for loc in locs[:5]))
    if f.get("status") == "needs-verification":
        head.append("> The audit could not fully confirm this finding. Check it before you fix it.")
    project = doc.get("project", {})
    footer = (f"<sub>Opened from an agent-audit-skills audit of `{project.get('name', 'this project')}`"
              + (f" at `{project['commit'][:12]}`" if project.get("commit") else "")
              + f". Later runs use the fingerprint below to find this issue instead of opening a new one.</sub>\n"
              f"<!-- {MARKER}: {fp} -->")
    body = "\n\n".join(["\n".join(head), help_markdown(f), "---", footer])
    return {"id": f["id"], "fingerprint": fp, "severity": sev,
            "title": redact(f"[{sev.capitalize()}] {f['title']}")[:240],
            "labels": [base_label, f"severity:{sev}", f"area:{f['area']}"],
            "body": redact(body), "location": location_text(f)}


def select(doc: dict, min_sev: str, limit: int) -> list[dict]:
    floor = SEVERITIES.index(min_sev)
    picked = [f for f in doc["findings"] if f.get("status", "open") in OPEN and not f.get("suppressed")
              and SEVERITIES.index(f["severity"]) >= floor]
    picked.sort(key=lambda f: (-SEVERITIES.index(f["severity"]), f["id"]))
    return picked[:limit]


def gh(*args: str) -> subprocess.CompletedProcess:
    cmd = shlex.split(os.environ.get("AAS_GH", "gh")) + list(args)
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def existing_fingerprints(repo: str, folder: Path) -> dict[str, str]:
    """Fingerprints already tracked: issues in the repo (no label filter, which can lag behind new
    issues) plus everything earlier runs recorded in created.json."""
    found = {}
    prev = folder / "created.json"
    if prev.exists():
        for c in json.loads(prev.read_text(encoding="utf-8") or "[]"):
            found[c["fingerprint"]] = c.get("url", "")
    r = gh("issue", "list", "--repo", repo, "--state", "all", "--limit", "1000", "--json", "number,url,body")
    if r.returncode != 0:
        raise SystemExit(f"gh issue list failed: {r.stderr.strip()[:300]}")
    for issue in json.loads(r.stdout or "[]"):
        for fp in MARKER_RE.findall(issue.get("body") or ""):
            found[fp] = issue.get("url", f"#{issue.get('number')}")
    return found


def ensure_labels(repo: str, labels: set[str]) -> None:
    r = gh("label", "list", "--repo", repo, "--limit", "500", "--json", "name")
    have = {x["name"] for x in json.loads(r.stdout or "[]")} if r.returncode == 0 else set()
    for name in sorted(labels - have):
        sev = name.split(":", 1)[1] if name.startswith("severity:") else ""
        gh("label", "create", name, "--repo", repo, "--color", LABEL_COLORS.get(sev, "5319E7"),
           "--description", "From an agent-audit-skills audit")


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        return 2
    out = Path(sys.argv[1])
    src = out / "findings.json"
    if not src.exists():
        print(f"✗ {src} not found")
        return 2
    doc = json.loads(src.read_text(encoding="utf-8"))
    errors = validate(doc)
    if errors:
        print("✗ findings.json is invalid:\n  " + "\n  ".join(errors[:10]))
        return 2
    min_sev = arg("--min-severity", "medium")
    if min_sev not in SEVERITIES:
        print(f"✗ --min-severity must be one of {', '.join(SEVERITIES)}")
        return 2
    repo, label = arg("--repo"), arg("--label", "audit")
    ref = arg("--ref") or doc.get("project", {}).get("commit")
    if repo and not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        print("✗ --repo must look like owner/name")
        return 2
    issues = [build_issue(f, doc, repo, ref, label) for f in select(doc, min_sev, int(arg("--max", "50")))]

    folder = out / "issues"
    folder.mkdir(exist_ok=True)
    for i in issues:
        (folder / f"{i['id']}.md").write_text(f"# {i['title']}\n\nLabels: {', '.join(i['labels'])}\n\n{i['body']}\n",
                                              encoding="utf-8")
    (folder / "issues.json").write_text(json.dumps(issues, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✓ {len(issues)} issue(s) at {min_sev}+ written to {folder}")

    if "--create" not in sys.argv:
        if issues:
            print("  Preview only. To open them on GitHub (with the user's OK):\n"
                  f"  python3 {Path(__file__).name} {out} --create --repo <owner/name>")
        return 0
    if not repo:
        print("✗ --create needs --repo owner/name")
        return 2
    known = existing_fingerprints(repo, folder)
    todo = [i for i in issues if i["fingerprint"] not in known]
    for i in issues:
        if i["fingerprint"] in known:
            print(f"- {i['id']}: already tracked in {known[i['fingerprint']]}")
    if todo:
        ensure_labels(repo, {lb for i in todo for lb in i["labels"]})
    prev = folder / "created.json"
    created, failed = (json.loads(prev.read_text(encoding="utf-8") or "[]") if prev.exists() else []), 0
    new = 0
    for i in todo:
        body_file = folder / f"{i['id']}.body.md"
        body_file.write_text(i["body"], encoding="utf-8")
        args = ["issue", "create", "--repo", repo, "--title", i["title"], "--body-file", str(body_file)]
        for lb in i["labels"]:
            args += ["--label", lb]
        r = gh(*args)
        body_file.unlink(missing_ok=True)
        if r.returncode == 0:
            url = (r.stdout or "").strip().splitlines()[-1] if r.stdout.strip() else ""
            created.append({"id": i["id"], "fingerprint": i["fingerprint"], "url": url})
            new += 1
            print(f"✓ {i['id']}: {url}")
        else:
            failed += 1
            print(f"✗ {i['id']}: {(r.stderr or '').strip()[:200]}")
    (folder / "created.json").write_text(json.dumps(created, indent=2), encoding="utf-8")
    print(f"Created {new}, skipped {len(issues) - len(todo)} already tracked, failed {failed}.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
