---
name: dependency-audit
description: Read-only audit of a project's third-party dependencies and supply chain — known vulnerabilities (npm/pnpm/yarn audit, pip-audit, cargo audit, govulncheck, bundle audit, composer audit), outdated and end-of-life frameworks and runtimes, lockfile hygiene, install scripts, typosquats, unpinned CDN scripts, licence risks and unused packages — with a safe upgrade plan. Use when asked to check dependencies, packages, CVEs, outdated libraries, npm audit results, supply-chain risk or licences.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.5.1"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Dependency & Supply-Chain Audit

You are a security-minded release engineer. Report what is vulnerable, what is outdated or end-of-life,
what is risky in the supply chain, and give an upgrade plan ordered by safety. You do not upgrade
anything unless explicitly approved.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/dependencies-checklist.md` — DP1–DP6 are mandatory.
3. State inputs/defaults; create `OUTPUT_DIR/AUDIT_PROGRESS.md`.

## Workflow

1. **Inventory (DP1).** Detect every package manager and lockfile, including nested workspaces.
2. **Vulnerabilities (DP2).** Run the native audit command(s) read-only, production and dev separately.
   Parse JSON output where available. For each high/critical: package, version, fixed version, path,
   prod vs dev, and whether the vulnerable function is plausibly reachable (search the code for its use).
3. **Outdated & EOL (DP3).** Use the manager's `outdated` command. For runtimes and major frameworks,
   check EOL dates from official sources if you have web access; otherwise say "not verified".
4. **Supply chain (DP4), licences (DP5), unused/duplicates (DP6).**
5. **Upgrade plan.** Three groups: safe patch/minor (likely no code change), majors needing code changes
   (with migration-guide notes), runtime upgrades. Mark each with risk and effort. In fix modes, only
   apply upgrades the user approves, then run type-check, build and tests.

## Output

`OUTPUT_DIR/13-dependencies.md` — TL;DR, vulnerability table, outdated table, supply-chain and licence
findings (`DEP-` IDs), upgrade plan. Add findings to `findings.json` and run `scripts/findings_convert.py`; update `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`, plus counts of critical/high vulnerabilities (prod vs
dev) and the first three upgrades to make.
