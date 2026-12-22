#!/usr/bin/env python3
"""Self-test for shared/scripts/recon.py on fixtures/vulnerable-shop (CI, no agent, no network)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECON = ROOT / "shared" / "scripts" / "recon.py"
FAKE = json.loads((ROOT / "fixtures/expected/vulnerable-shop.json").read_text())["fake_secret_values"]


def run(repo: Path) -> str:
    return subprocess.run([sys.executable, str(RECON), ".", "--out", "docs/audit/t"], cwd=repo,
                          capture_output=True, text=True, check=True).stdout


def main() -> int:
    checks = {}
    with tempfile.TemporaryDirectory() as d:
        repo = Path(d) / "shop"
        shutil.copytree(ROOT / "fixtures" / "vulnerable-shop", repo)
        for args in (["init", "-q"], ["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "i"]):
            subprocess.run(["git", *args], cwd=repo, check=True)
        first = run(repo)
        rec = json.loads((repo / "docs/audit/t/recon.json").read_text())
        checks["stacks detected"] = {"nextjs", "supabase", "stripe", "postgres", "docker"} <= set(rec["stacks"])
        env = next(e for e in rec["env_and_secret_files"] if e["path"] == ".env")
        checks[".env flagged as tracked and in history"] = env["tracked"] and env["in_history"] and not env["ignored"]
        checks["env key names listed"] = "STRIPE_SECRET_KEY" in env["key_names"]
        checks["client-exposed service role key found"] = "NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY" in rec["client_exposed_env_names"]
        checks["payment files found"] = any("webhooks/stripe" in p for p in rec["payment_signal_files"])
        checks["agent config files found"] = {".claude/settings.json", ".mcp.json", ".cursor/rules/project-setup.mdc"} <= set(
            rec["agent_config_files"])
        checks["AI stack and LLM files found"] = "ai-llm" in rec["stacks"] and {
            "app/api/assistant/route.ts", "lib/ai.ts", "app/api/admin/products/[id]/summary/route.ts"} <= set(rec["llm_signal_files"])
        checks["UI component without SDK calls is not an LLM file"] = "components/AssistantMessage.tsx" not in rec["llm_signal_files"]
        checks["api spec and tenant signal keys present"] = rec["api_spec_files"] == [] and isinstance(rec["tenant_signal_files"], list)
        blob = first + (repo / "docs/audit/t/recon.json").read_text()
        checks["no secret values printed or stored"] = not any(v in blob for v in FAKE)
        checks["cache reused on same tree"] = "reused cached" in run(repo)
        (repo / "new.ts").write_text("export const x = 1;\n")
        checks["cache invalidated when tree changes"] = "wrote" in run(repo)
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
