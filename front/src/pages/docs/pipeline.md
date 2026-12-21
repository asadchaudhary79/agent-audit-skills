---
layout: ../../layouts/DocsLayout.astro
title: The audit pipeline
description: Every skill follows the same six steps, so findings are grounded in the code and the same across skills.
editPath: src/pages/docs/pipeline.md
---

```text
recon.py ──► prescan.py ──► agent review ──► false-positive gate ──► verify_findings.py ──► findings_convert.py
 (cached)    (tools first)   (logic bugs)     (refute Medium+)        (file:line + snippet)    (CSV + SARIF)
```

The helper scripts ship inside every skill folder and use only the Python standard library, plus any scanners you already have.

## 1. Recon

`recon.py` maps the repository once and caches `recon.json`: git facts, detected stacks, manifests, infrastructure files, migrations, env files (**key names only**, never values), client-exposed env names, entry points, payment-related files, size, largest files and churn.

The cache is reused while the commit and the number of changed files stay the same, so later skills don't scan again. The detected stacks decide which [stack packs](/docs/stack-packs/) load.

## 2. Prescan

`prescan.py` runs deterministic scanners before the agent reads code: Semgrep with 28 local rules (offline), gitleaks with redaction, hadolint, zizmor and squawk. Results are **candidates**, not findings. See [Prescan and scanners](/docs/prescan/).

## 3. Agent review

The agent spends its reasoning where tools are blind: authorization and ownership checks, idempotency and race conditions, business logic and the data model. It works through the skill's checklist, loading only the sections that apply.

## 4. False-positive gate

Every Medium or higher finding lists the controls that would make it false (a middleware matcher, an RLS policy, input validation upstream…) and checks for each one in the code. The result is recorded as `stands`, `downgraded` or `refuted`. See [Verification](/docs/verification/).

## 5. Verification

`verify_findings.py` opens every reported `file:line`, checks the quoted snippet is really there and flags evidence that looks like a secret. Failed findings become `needs-verification`.

## 6. Report

`findings_convert.py` validates `findings.json`, applies accepted risks and writes `findings.csv` and `findings.sarif`. The skill then writes its Markdown report.

## Run the helpers yourself

They work outside an agent too, from any skill folder:

```bash
S=~/.claude/skills/security-audit/scripts
python3 $S/recon.py . --out docs/audit/2026-12-21
python3 $S/prescan.py . --out docs/audit/2026-12-21
python3 $S/verify_findings.py docs/audit/2026-12-21
python3 $S/findings_convert.py docs/audit/2026-12-21
```
