#!/usr/bin/env python3
"""Read-only project reconnaissance with a shared cache (recon.json) and stack detection.

Every audit skill starts here. The first skill writes OUTPUT_DIR/recon.json; later skills reuse it
as long as the commit and the working-tree state are unchanged, so the repository is not re-scanned
once per skill. Never prints the contents of env or secret files: key NAMES only. No network, no writes
outside OUTPUT_DIR.

Usage:
    python3 recon.py [repo_root] --out <OUTPUT_DIR> [--refresh] [--quiet]
Prints a short Markdown summary and writes <OUTPUT_DIR>/recon.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", "vendor", "coverage", ".venv", "venv",
             "__pycache__", ".turbo", ".expo", "Pods", ".gradle", "target", "out"}
CODE_EXT = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".go", ".rb", ".php", ".java", ".kt", ".swift",
            ".rs", ".cs", ".dart", ".vue", ".svelte", ".sql"}
MANIFESTS = ["package.json", "pnpm-lock.yaml", "package-lock.json", "yarn.lock", "bun.lockb", "bun.lock",
             "pnpm-workspace.yaml", "turbo.json", "nx.json", "requirements.txt", "pyproject.toml", "poetry.lock",
             "uv.lock", "Pipfile", "Pipfile.lock", "go.mod", "Cargo.toml", "Cargo.lock", "Gemfile", "Gemfile.lock",
             "composer.json", "composer.lock", "pom.xml", "build.gradle", "build.gradle.kts", "pubspec.yaml",
             "Podfile", ".nvmrc", ".node-version", ".python-version", ".tool-versions"]
INFRA = ["Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yaml", "vercel.json", "netlify.toml",
         "fly.toml", "render.yaml", "serverless.yml", "wrangler.toml", "Procfile", ".github/workflows",
         ".gitlab-ci.yml", "bitbucket-pipelines.yml", "terraform", "k8s", "helm"]
ENTRY_HINTS = re.compile(r"(^|/)(app/api/|pages/api/|routes?/|controllers?/|functions/|webhooks?/|api/)"
                         r"|(^|/)(route|middleware|actions|urls|views|routes)\.(ts|js|py)$|\.controller\.ts$")
PAY_RX = re.compile(r"stripe|paypal|paddle|razorpay|braintree|adyen|lemonsqueezy|checkout|payment_?intent|"
                    r"idempoten|refund|payout|wallet|invoice", re.I)
CLIENT_ENV_RX = re.compile(r"\b(?:NEXT_PUBLIC|VITE|REACT_APP|EXPO_PUBLIC|PUBLIC|NUXT_PUBLIC)_[A-Z0-9_]+")
AGENT_CONFIG_RX = re.compile(r"(^|/)(\.claude/(settings(\.local)?\.json|commands/|agents/|skills/|hooks/)|CLAUDE\.md$|AGENTS\.md$|"
                             r"GEMINI\.md$|\.mcp\.json$|\.cursor/(rules/|mcp\.json$)|\.cursorrules$|\.windsurfrules$|"
                             r"\.windsurf/|\.gemini/settings\.json$|\.codex/|\.github/(copilot-instructions\.md$|instructions/|"
                             r"prompts/)|\.vscode/mcp\.json$|\.continue/|\.aider)")
API_SPEC_RX = re.compile(r"(^|/)(openapi|swagger)[^/]*\.(ya?ml|json)$|\.(graphql|gql|proto)$", re.I)
TENANT_RX = re.compile(r"\b(tenant_?id|org(anization)?_?id|workspace_?id|team_?id|account_?id)\b", re.I)

LLM_RX = re.compile(r"""(from ['"](openai|@anthropic-ai/sdk|ai|@ai-sdk/[\w-]+|langchain|@langchain/[\w-]+|llamaindex|@google/genai|cohere-ai|ollama)['"]|"""
                    r"""require\(['"](openai|@anthropic-ai/sdk|langchain)['"]\)|^\s*(from|import) (openai|anthropic|langchain\w*|llama_index|google\.genai|litellm)\b|"""
                    r"""chat\.completions\.create|messages\.create\(|responses\.create\(|\b(generateText|streamText|generateObject)\()""", re.M)
SECRET_FILE_RX = re.compile(r"(^|/)(\.env(\..+)?|[^/]*\.env|[^/]*\.pem|[^/]*\.key|[^/]*\.p12|serviceAccount[^/]*\.json|"
                            r"[^/]*credentials[^/]*\.json|\.npmrc)$")

# stack -> (package names, python packages, files/dirs)
STACKS = {
    "nextjs": ({"next"}, set(), ["next.config.js", "next.config.mjs", "next.config.ts"]),
    "react": ({"react"}, set(), []),
    "vue": ({"vue", "nuxt"}, set(), ["nuxt.config.ts"]),
    "sveltekit": ({"@sveltejs/kit"}, set(), ["svelte.config.js"]),
    "expo": ({"expo"}, set(), []),
    "react-native": ({"react-native"}, set(), []),
    "express": ({"express"}, set(), []),
    "nestjs": ({"@nestjs/core"}, set(), []),
    "supabase": ({"@supabase/supabase-js", "@supabase/ssr"}, {"supabase"}, ["supabase/config.toml", "supabase/migrations"]),
    "firebase": ({"firebase", "firebase-admin"}, {"firebase-admin"}, ["firebase.json", "firestore.rules"]),
    "stripe": ({"stripe", "@stripe/stripe-js", "@stripe/react-stripe-js"}, {"stripe"}, []),
    "prisma": ({"prisma", "@prisma/client"}, set(), ["prisma/schema.prisma"]),
    "drizzle": ({"drizzle-orm"}, set(), ["drizzle.config.ts"]),
    "mongodb": ({"mongoose", "mongodb"}, {"pymongo", "motor", "mongoengine"}, []),
    "postgres": ({"pg", "postgres", "@neondatabase/serverless"}, {"psycopg", "psycopg2", "psycopg2-binary", "asyncpg"}, []),
    "django": (set(), {"django"}, ["manage.py"]),
    "fastapi": (set(), {"fastapi"}, []),
    "flask": (set(), {"flask"}, []),
    "ai-llm": ({"openai", "@anthropic-ai/sdk", "ai", "langchain", "@langchain/core"}, {"openai", "anthropic", "langchain"}, []),
    "docker": (set(), set(), ["Dockerfile", "docker-compose.yml", "compose.yaml"]),
    "github-actions": (set(), set(), [".github/workflows"]),
}


def git(root: Path, *args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        return ""


def walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            p = Path(dirpath) / name
            yield p, p.relative_to(root).as_posix()


def py_deps(root: Path) -> set[str]:
    names = set()
    for fname in ("requirements.txt", "pyproject.toml", "Pipfile"):
        p = root / fname
        if p.exists():
            for m in re.finditer(r"(?im)^[\s\"']*([A-Za-z0-9_.\-]+)\s*(?:[=<>~!\[;\"']|$)", p.read_text(errors="ignore")):
                names.add(m.group(1).lower().replace("_", "-"))
    return names


def js_deps(root: Path, files: list[str]) -> tuple[set[str], dict]:
    names, versions = set(), {}
    for rel in [f for f in files if f.endswith("package.json")][:40]:
        try:
            data = json.loads((root / rel).read_text(encoding="utf-8"))
        except Exception:
            continue
        for sec in ("dependencies", "devDependencies", "peerDependencies"):
            for k, v in (data.get(sec) or {}).items():
                names.add(k)
                versions.setdefault(k, v)
    return names, versions


def env_key_names(p: Path) -> list[str]:
    keys = []
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
        if m:
            keys.append(m.group(1))
    return sorted(set(keys))


def build(root: Path) -> dict:
    files = [rel for _, rel in walk(root)]
    is_git = git(root, "rev-parse", "--is-inside-work-tree") == "true"
    tracked = set(git(root, "ls-files").splitlines()) if is_git else set()
    js, js_versions = js_deps(root, files)
    py = py_deps(root)
    stacks = []
    for name, (jsn, pyn, paths) in STACKS.items():
        if js & jsn or py & pyn or any((root / p).exists() for p in paths):
            stacks.append(name)
    if "postgres" not in stacks and any(f.endswith(".sql") and "migration" in f for f in files):
        stacks.append("postgres")

    env_files = []
    for rel in files:
        if SECRET_FILE_RX.search(rel):
            entry = {"path": rel}
            if is_git:
                entry["ignored"] = subprocess.run(["git", "check-ignore", "-q", rel], cwd=root).returncode == 0
                entry["tracked"] = rel in tracked
                entry["in_history"] = bool(git(root, "log", "--all", "--format=%h", "-1", "--", rel))
            if re.search(r"(^|/)(\.env(\..+)?|[^/]*\.env)$", rel):
                entry["key_names"] = env_key_names(root / rel)
            env_files.append(entry)

    code_files = [f for f in files if Path(f).suffix in CODE_EXT]
    client_env, pay_files, entries, sizes, tenant_files, llm_files = set(), [], [], [], [], []
    markers = {"TODO": 0, "FIXME": 0, "HACK": 0, "ts_ignore": 0, "explicit_any": 0, "eslint_disable": 0, "use_server_files": 0}
    loc_by_ext: dict[str, int] = {}
    for rel in code_files:
        try:
            text = (root / rel).read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        n = text.count("\n") + 1
        loc_by_ext[Path(rel).suffix] = loc_by_ext.get(Path(rel).suffix, 0) + n
        sizes.append((n, rel))
        client_env.update(CLIENT_ENV_RX.findall(text))
        if PAY_RX.search(text) and not rel.endswith((".lock", "lock.json")):
            pay_files.append(rel)
        if ENTRY_HINTS.search(rel):
            entries.append(rel)
        if TENANT_RX.search(text):
            tenant_files.append(rel)
        if LLM_RX.search(text):
            llm_files.append(rel)
        for k in ("TODO", "FIXME", "HACK"):
            markers[k] += len(re.findall(rf"\b{k}\b", text))
        markers["ts_ignore"] += len(re.findall(r"@ts-(?:ignore|expect-error)", text))
        if rel.endswith((".ts", ".tsx")):
            markers["explicit_any"] += len(re.findall(r":\s*any\b|\bas any\b|<any>", text))
        markers["eslint_disable"] += text.count("eslint-disable")
        if re.search(r"^\s*['\"]use server['\"]", text, re.M):
            markers["use_server_files"] += 1

    churn = []
    if is_git:
        counts: dict[str, int] = {}
        for line in git(root, "log", "--since=12.months", "--name-only", "--format=").splitlines():
            if line and not re.search(r"lock", line):
                counts[line] = counts.get(line, 0) + 1
        churn = sorted(counts.items(), key=lambda x: -x[1])[:15]

    return {
        "schema": "recon/1",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "root": str(root.resolve().name),
        "git": {
            "is_repo": is_git,
            "branch": git(root, "rev-parse", "--abbrev-ref", "HEAD") if is_git else None,
            "commit": git(root, "rev-parse", "--short", "HEAD") if is_git else None,
            "first_commit": (git(root, "log", "--reverse", "--format=%ad", "--date=short").splitlines() or [None])[0] if is_git else None,
            "last_commit": git(root, "log", "-1", "--format=%ad", "--date=short") if is_git else None,
            "commit_count": int(git(root, "rev-list", "--count", "HEAD") or 0) if is_git else 0,
            "contributors_90d": len(set(git(root, "log", "--since=90.days", "--format=%ae").splitlines()) - {""}) if is_git else 0,
            "dirty_files": len([l for l in git(root, "status", "--porcelain").splitlines() if l]) if is_git else 0,
        },
        "stacks": stacks,
        "dependencies": {"js_count": len(js), "py_count": len(py),
                         "key_versions": {k: js_versions[k] for k in sorted(js_versions)
                                          if k in {"next", "react", "express", "stripe", "@supabase/supabase-js", "prisma",
                                                   "@prisma/client", "drizzle-orm", "mongoose", "expo", "react-native",
                                                   "jsonwebtoken", "typescript"}}},
        "manifests": [m for m in MANIFESTS if (root / m).exists()],
        "nested_package_json": [f for f in files if f.endswith("package.json") and f != "package.json"][:30],
        "infra": [p for p in INFRA if (root / p).exists()],
        "migrations": sorted({str(Path(f).parent) for f in files if re.search(r"(^|/)migrations?/", f)})[:10],
        "env_and_secret_files": env_files,
        "client_exposed_env_names": sorted(client_env)[:80],
        "entry_points": sorted(entries)[:200],
        "payment_signal_files": sorted(pay_files)[:60],
        "tenant_signal_files": sorted(tenant_files)[:60],
        "llm_signal_files": sorted(llm_files)[:60],
        "api_spec_files": sorted(f for f in files if API_SPEC_RX.search(f))[:30],
        "agent_config_files": sorted(f for f in files if AGENT_CONFIG_RX.search(f))[:60],
        "loc_by_extension": dict(sorted(loc_by_ext.items(), key=lambda x: -x[1])),
        "largest_files": [{"path": r, "lines": n} for n, r in sorted(sizes, reverse=True)[:15]],
        "most_changed_12m": [{"path": p, "commits": c} for p, c in churn],
        "markers": markers,
        "docs": [d for d in ("README.md", "CLAUDE.md", "AGENTS.md", "CONTRIBUTING.md", "CHANGELOG.md", "SECURITY.md",
                             "docs", ".env.example", ".env.sample") if (root / d).exists()],
        "file_count": len(files),
    }


def summary(r: dict) -> str:
    g = r["git"]
    lines = [f"# Recon — {r['root']}",
             f"- Commit: {g.get('commit')} on {g.get('branch')} · {g.get('commit_count')} commits · dirty files: {g.get('dirty_files')}",
             f"- Stacks detected: {', '.join(r['stacks']) or 'none'}",
             f"- Files: {r['file_count']} · LOC: " + ", ".join(f"{k} {v}" for k, v in list(r['loc_by_extension'].items())[:6]),
             f"- Manifests: {', '.join(r['manifests']) or 'none'} · Infra: {', '.join(r['infra']) or 'none'}",
             f"- Entry points: {len(r['entry_points'])} · Payment-signal files: {len(r['payment_signal_files'])}"
             f" · Tenant-signal files: {len(r.get('tenant_signal_files', []))} · API specs: {len(r.get('api_spec_files', []))}"
             f" · LLM-signal files: {len(r.get('llm_signal_files', []))}",
             f"- Agent config files: {', '.join(r.get('agent_config_files', [])) or 'none'}",
             f"- Client-exposed env names: {', '.join(r['client_exposed_env_names']) or 'none'}"]
    for e in r["env_and_secret_files"]:
        flags = [k for k in ("tracked", "in_history") if e.get(k)] + (["NOT ignored"] if e.get("ignored") is False else [])
        lines.append(f"- Secret-like file: {e['path']} [{', '.join(flags) or 'ignored, untracked'}]"
                     + (f" keys: {', '.join(e['key_names'])}" if e.get("key_names") else ""))
    lines.append("- Markers: " + ", ".join(f"{k}={v}" for k, v in r["markers"].items()))
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=".", type=Path)
    ap.add_argument("--out", type=Path, required=True, help="OUTPUT_DIR; recon.json is written here")
    ap.add_argument("--refresh", action="store_true", help="ignore the cache")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    cache = args.out / "recon.json"
    head = git(args.root, "rev-parse", "--short", "HEAD")
    try:
        out_rel = args.out.resolve().relative_to(args.root.resolve()).as_posix()
        status = git(args.root, "status", "--porcelain", "--untracked-files=all", "--", ".", f":(exclude){out_rel}")
    except ValueError:  # OUTPUT_DIR outside the repo
        status = git(args.root, "status", "--porcelain", "--untracked-files=all")
    dirty = len([l for l in status.splitlines() if l])
    if cache.exists() and not args.refresh:
        try:
            old = json.loads(cache.read_text(encoding="utf-8"))
            if old["git"].get("commit") == head and head and old["git"].get("dirty_files") == dirty:
                if not args.quiet:
                    print(summary(old) + "\n\n_(reused cached recon.json — same commit and working tree)_")
                return 0
        except Exception:
            pass
    rec = build(args.root)
    rec["git"]["dirty_files"] = dirty
    cache.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    if not args.quiet:
        print(summary(rec) + f"\n\n_(wrote {cache})_")
    return 0


if __name__ == "__main__":
    sys.exit(main())
