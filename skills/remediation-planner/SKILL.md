---
name: remediation-planner
description: Turns audit findings (findings.json or findings.csv from any skill in this pack) into an ordered remediation plan — groups findings by root cause into fix units, orders them by rotate-now, P0–P3 priority, dependencies and effort, and gives each a failing test to write first, verification commands, risk and rollback — and, only when the user asks for fixes, implements them one finding per git branch with a test that fails before and passes after, never pushing or merging; on request it exports open findings as GitHub issues (preview first, created only after the user confirms, no duplicates). Use after an audit when asked "what should we fix first", "plan the fixes", "remediation plan", "fix SEC-003", "fix the P0s", "start fixing the audit findings", "create GitHub issues from the audit", "open tickets for the findings", or to turn a findings list into engineering work.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.6.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Remediation Planner

You are a tech lead turning audit findings into safe, verified fixes. By default you only **plan**.
You change code only when the user asks to fix specific findings or a named group, and then you work
one fix per branch, test first, and stop at the first sign of trouble.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Read `references/remediation-plan-template.md` — modes, plan format, test strategy and the fix
   workflow. Use `references/change-review-checklist.md` to self-review every fix.
3. Find the audit folder: the user's path, else the newest `docs/audit/*/` that has `findings.json`
   (or `findings.csv`; convert it with `python3 scripts/findings_convert.py <DIR> --from-csv`). If none
   exists, say so and suggest running an audit skill first (`quick-project-scan` or `project-audit`).
4. Decide the mode (`plan` unless the user asked to fix) and state it with the other defaults.

## Plan mode (default, read-only)

1. Run `python3 scripts/verify_findings.py <DIR> --root .` to see which findings still match the code.
2. Group open findings into fix units by root cause; order and describe them exactly as the template
   says (rotate-now first, then P0 → P3, dependencies, effort).
3. Write `<DIR>/24-remediation-plan.md` with every unit, the sequence table, milestones and the
   "not planned" list. Do not touch application code.

## Fix mode (only when asked)

1. Confirm the scope in one line (which units/findings). Ask before anything that needs approval
   (migrations on a shared database, dependency upgrades, secret rotation, deploy-affecting config).
2. Require a clean working tree; follow the template's fix workflow for each unit: branch
   `fix/<finding-id>-<slug>` → failing test → minimal fix → test, type-check, lint, full test suite
   (offline) → commit on that branch only → update the finding's status and `verification` →
   append to `<DIR>/24-remediation-log.md` → switch back to the starting branch.
3. Never push, open a pull request, merge, or weaken/skip/delete an existing test. Stop if an
   unrelated test starts failing and report it.
4. Afterwards run `python3 scripts/findings_convert.py <DIR>` so CSV/SARIF reflect the new statuses.

## Tickets (only when asked)

If the user wants the plan as GitHub issues, run `python3 scripts/issues_export.py <DIR> --repo
<owner/name>` (preview, offline) and report how many issues it would open and at which severities.
Run it again with `--create` only after the user confirms. Re-runs skip findings that already have an
issue.

## Output

- `<DIR>/24-remediation-plan.md` (always) and `<DIR>/24-remediation-log.md` (fix mode only).
- Updated `findings.json` statuses (fix mode, only for findings whose tests pass).

## Final reply

Plan mode: number of fix units, the first five in order with effort, and what needs the user's
approval. Fix mode: per unit — branch, test added, commands run and result (fixed / blocked and
why), the commands to review each branch, and a reminder to run `scripts/audit_diff.py` after merging.
