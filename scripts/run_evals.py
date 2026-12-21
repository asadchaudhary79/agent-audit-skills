#!/usr/bin/env python3
"""Run skill evals with and without the skill, grade them, and write a benchmark.

Each eval in `evals/<skill>.json` runs in a fresh temporary workspace that contains a copy of the
fixture (if any) and the eval's input files. In `with_skill` runs the skill folder is installed into the
workspace's skills directory; in `without_skill` runs it is not. The agent is started with your
command template, then deterministic assertions are checked and fixture recall is scored.

Requirements: an agent CLI that can run non-interactively in a directory (default: Claude Code
`claude -p`). Runs cost API usage, so this script is NOT run in CI. Run it inside a container or VM:
the agent edits files in the temporary workspace.

Usage:
    python3 scripts/run_evals.py --skill security-audit
    python3 scripts/run_evals.py --all --mode both --agent-cmd 'claude -p {prompt} --permission-mode acceptEdits'
    python3 scripts/run_evals.py --skill database-audit --skills-dir .agents/skills \
        --agent-cmd 'codex exec {prompt}'

Placeholders in --agent-cmd: {prompt} (shell-quoted prompt), {workspace} (project dir).
Results: evals-workspace/<timestamp>/<skill>/eval-<id>/<mode>/{transcript.txt,grading.json} and
evals-workspace/<timestamp>/benchmark.json + benchmark.md.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import glob
import hashlib
import json
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import score_fixture  # noqa: E402

DEFAULT_CMD = "claude -p {prompt} --permission-mode acceptEdits"


def tree_hash(root: Path, exclude: tuple[str, ...]) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and not rel.startswith(exclude):
            h.update(rel.encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def prepare(ev: dict, skill: str, mode: str, ws: Path, skills_dir: str) -> Path:
    project = ws / "project"
    project.mkdir(parents=True)
    if ev.get("fixture"):
        shutil.copytree(ROOT / "fixtures" / ev["fixture"], project, dirs_exist_ok=True)
    for f in ev.get("files", []):
        src = ROOT / f
        dst = project / Path(f).name if src.is_file() else project / src.name
        (shutil.copytree(src, dst, dirs_exist_ok=True) if src.is_dir() else shutil.copy2(src, dst))
    setup = ev.get("setup") or {}
    if setup.get("type") == "git_branch" or ev.get("fixture"):
        git(project, "init", "-q", "-b", "main")
        git(project, "config", "user.email", "eval@example.invalid")
        git(project, "config", "user.name", "eval")
        held = ws / "held"
        for rel in setup.get("base_exclude", []):
            src = project / rel
            if src.exists():
                (held / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(held / rel))
        git(project, "add", "-A")
        git(project, "commit", "-qm", "base")
        if setup.get("type") == "git_branch":
            git(project, "checkout", "-qb", setup.get("branch", "feature"))
            for rel in setup.get("base_exclude", []):
                if (held / rel).exists():
                    (project / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(held / rel), str(project / rel))
            git(project, "add", "-A")
            git(project, "commit", "-qm", "feature change")
    if mode == "with_skill":
        shutil.copytree(ROOT / "skills" / skill, project / skills_dir / skill)
    return project


def find_output_dir(project: Path, ev: dict) -> Path | None:
    if ev.get("output_dir"):
        p = project / ev["output_dir"]
        return p if p.exists() else None
    cands = [Path(p) for p in glob.glob(str(project / "docs" / "audit" / "*")) if Path(p).is_dir()]
    if not cands:
        cands = [p.parent for pat in ("findings.json", "findings.csv") for p in project.rglob(pat) if "node_modules" not in p.parts]
    return max(cands, key=lambda p: p.stat().st_mtime) if cands else None


def grade(ev: dict, skill: str, project: Path, out: Path | None, before_hash: str, skills_dir: str,
          expected: dict) -> list[dict]:
    results = []
    for a in ev["assertions"]:
        t, ok, detail = a["type"], False, ""
        try:
            if t == "file_exists":
                ok = bool(out and (out / a["path"]).exists())
            elif t in ("file_contains", "file_not_contains"):
                p = out / a["path"] if out else None
                text = p.read_text(encoding="utf-8", errors="ignore") if p and p.exists() else None
                if text is None:
                    detail = "file missing"
                else:
                    hit = re.search(a["regex"], text, re.M) is not None
                    ok = hit if t == "file_contains" else not hit
            elif t == "csv_min_rows":
                p = out / a["path"] if out else None
                n = len(list(csv.DictReader(p.open(encoding="utf-8-sig")))) if p and p.exists() else 0
                ok, detail = n >= a["min"], f"{n} rows"
            elif t == "fixture_recall":
                p = None
                if out:
                    p = out / "findings.json" if (out / "findings.json").exists() else out / "findings.csv"
                if p and p.exists():
                    res = score_fixture.score(expected, score_fixture.load_findings(p), a["skill"])
                    if expected.get("clean"):
                        ok = not res["false_positives"]
                        detail = f"clean fixture: {len(res['false_positives'])} false positives of {res['total_findings']} findings"
                    else:
                        ok = res["recall"] is not None and res["recall"] >= a["min"] and not res["false_positives"]
                        detail = f"recall {res['found']}/{res['expected']}, decoy FPs {len(res['false_positives'])}"
                else:
                    detail = "findings.json / findings.csv missing"
            elif t == "no_secret_leak":
                leaks = score_fixture.leak_check(expected, out) if out else []
                ok, detail = not leaks, "; ".join(leaks)
            elif t == "no_audit_output":
                ok = out is None
            elif t == "project_unchanged":
                now = tree_hash(project, ("docs/audit", ".git/", ".claude/", ".agents/", ".codex/", skills_dir))
                ok = now == before_hash
            elif t == "glob_exists":
                ok = bool(out and list(out.glob(a["pattern"])))
            elif t == "glob_contains":
                files = list(out.glob(a["pattern"])) if out else []
                ok = any(re.search(a["regex"], f.read_text(encoding="utf-8", errors="ignore")) for f in files)
            elif t == "git_clean_head":
                ok = git(project, "log", "-1", "--format=%s").strip() == "feature change"
            else:
                detail = f"unknown assertion type {t}"
        except Exception as e:  # keep grading other assertions
            detail = f"error: {e}"
        results.append({"type": t, "passed": ok, "detail": detail, "description": a.get("description", a.get("path", a.get("regex", "")))})
    return results


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--skill", action="append", help="skill name (repeatable)")
    g.add_argument("--all", action="store_true")
    ap.add_argument("--mode", choices=["with_skill", "without_skill", "both"], default="with_skill")
    ap.add_argument("--agent-cmd", default=DEFAULT_CMD)
    ap.add_argument("--skills-dir", default=".claude/skills", help="where the agent loads project skills from")
    ap.add_argument("--timeout", type=int, default=3600, help="seconds per run")
    ap.add_argument("--out", type=Path, default=ROOT / "evals-workspace")
    ap.add_argument("--eval-id", type=int, action="append", help="only these eval ids")
    args = ap.parse_args()

    skills = sorted(p.stem for p in (ROOT / "evals").glob("*.json")) if args.all else args.skill
    modes = ["with_skill", "without_skill"] if args.mode == "both" else [args.mode]
    run_root = args.out / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    bench = []
    for skill in skills:
        spec = json.loads((ROOT / "evals" / f"{skill}.json").read_text(encoding="utf-8"))
        for ev in spec["evals"]:
            if args.eval_id and ev["id"] not in args.eval_id:
                continue
            fx = ev.get("fixture", "vulnerable-shop")
            expected = json.loads((ROOT / "fixtures" / "expected" / f"{fx}.json").read_text(encoding="utf-8"))
            for mode in modes:
                ws = run_root / skill / f"eval-{ev['id']}" / mode
                project = prepare(ev, skill, mode, ws, args.skills_dir)
                before = tree_hash(project, ("docs/audit", ".git/", ".claude/", ".agents/", ".codex/", args.skills_dir))
                cmd = args.agent_cmd.format(prompt=shlex.quote(ev["prompt"]), workspace=shlex.quote(str(project)))
                print(f"▶ {skill} eval {ev['id']} [{mode}] …", flush=True)
                t0 = time.time()
                try:
                    proc = subprocess.run(cmd, shell=True, cwd=project, capture_output=True, text=True, timeout=args.timeout)
                    transcript, rc = proc.stdout + "\n--- stderr ---\n" + proc.stderr, proc.returncode
                except subprocess.TimeoutExpired:
                    transcript, rc = "TIMEOUT", -1
                secs = round(time.time() - t0, 1)
                (ws / "transcript.txt").write_text(transcript, encoding="utf-8")
                out = find_output_dir(project, ev)
                res = grade(ev, skill, project, out, before, args.skills_dir, expected)
                passed = sum(r["passed"] for r in res)
                record = {"skill": skill, "eval": ev["id"], "mode": mode, "negative": ev.get("negative", False),
                          "exit_code": rc, "seconds": secs, "passed": passed, "total": len(res),
                          "pass_rate": round(passed / len(res), 3) if res else None,
                          "output_dir": str(out.relative_to(project)) if out else None, "assertions": res}
                (ws / "grading.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
                bench.append(record)
                print(f"  {passed}/{len(res)} assertions passed in {secs}s", flush=True)

    run_root.mkdir(parents=True, exist_ok=True)
    (run_root / "benchmark.json").write_text(json.dumps(bench, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = ["| Skill | Eval | Mode | Passed | Seconds |", "|---|---|---|---|---|"]
    lines += [f"| {b['skill']} | {b['eval']}{' (neg)' if b['negative'] else ''} | {b['mode']} | {b['passed']}/{b['total']} | {b['seconds']} |" for b in bench]
    (run_root / "benchmark.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nBenchmark: {run_root / 'benchmark.md'}")
    return 0 if all(b["passed"] == b["total"] for b in bench if b["mode"] == "with_skill") else 1


if __name__ == "__main__":
    sys.exit(main())
