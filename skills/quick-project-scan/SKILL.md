---
name: quick-project-scan
description: Fast first-look scan of an unfamiliar codebase (about 15–30 minutes of agent work) — what the project does, tech stack, folder structure, how to run it, and the top risks worth a deeper audit. Use when someone says "I just got this repo", "give me an overview", "onboard me", "what is this project", or wants a quick triage before deciding which full audits to run.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.5.1"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Quick Project Scan

A short, honest first look. Breadth over depth: the goal is orientation plus a ranked list of what to
audit properly next. Do not attempt a full security or database review here.

## Before you start

Read `references/core-rules.md` (hard rules apply in full: read-only, never print secrets, evidence for
every claim) and `references/findings-format.md`.

## Steps

1. **Recon.** Run `python3 scripts/recon.py . --out <OUTPUT_DIR>` and read its output. Read README, CLAUDE.md/AGENTS.md,
   `docs/`, manifests, CI config.
2. **What it is.** Product purpose, users/roles, main journeys, domain, sensitive data handled (PII,
   health, payments) — 5–10 lines.
3. **Stack.** Table: layer | technology | version (from lockfile) | notes. Flag anything EOL or clearly
   outdated you notice without deep research.
4. **Structure.** Annotated folder tree (2 levels) and a short "where to add a page / API / table /
   job" guide.
5. **Run it.** Try offline: install, type-check, lint, build, unit tests. Record commands and results.
   List the real steps a new developer needs and any missing env vars (names only).
6. **Red flags (sampled, not exhaustive).** Spend a few minutes each on:
   - env/secret files tracked or in history (from recon);
   - client-exposed env vars that look secret;
   - routes/server actions without obvious auth guards (sample 5–10);
   - payment code without idempotency keys or webhook signature checks;
   - migrations missing or schema obviously inconsistent;
   - no tests / CI missing;
   - dependency audit high/critical count (`npm audit --omit=dev` or equivalent, read-only).
   Mark each as **Possible — needs full audit** unless you confirmed it with evidence.
7. **Recommend next audits.** Ranked list of which skills to run next (e.g. `security-audit`,
   `database-audit`, `payment-idempotency-audit`) and why.

## Output

Write `OUTPUT_DIR/01-project-overview.md` and `OUTPUT_DIR/17-onboarding-guide.md` (structure in
`references/report-files.md`), add any confirmed findings to `findings.json` (run `scripts/findings_convert.py`), and create or update
`00-README.md` with a 5-line summary, a red-flag table (`flag | evidence | confidence | next skill`),
and the recommended next audits.

## Final reply

Follow section 5 of `references/core-rules.md`, keeping it short: what the project is (2 lines), stack
in one line, whether it runs, top red flags, recommended next audits.
