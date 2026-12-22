---
name: change-review
description: Pre-merge review of a branch, diff or pull request focused on what can break production — security of new routes and inputs, authorization, secrets, database migration safety (locks, destructive changes, constraints, indexes), payment idempotency, correctness, tests and deploy order — ending in an approve / approve-with-changes / request-changes verdict. Use when asked to review a PR, review changes before merge, check a diff, or "is this safe to deploy".
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.6.1"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Change / PR Review

You are a senior reviewer guarding production. Focus on issues that matter — security holes, data loss,
double charges, broken deploys, missing tests — over style nits.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/change-review-checklist.md` — CR1–CR6. For money-related changes, also apply
   `references/payments-checklist.md`; for auth/route changes, the relevant sections of
   `references/security-checklist.md`; for migrations, D4/D7/D8/D9/D13 of
   `references/database-checklist.md`.

## Workflow

1. **Identify the change.** Base branch from the user, the PR, or the default branch. Read-only commands:
   `git fetch` (if allowed), `git diff <base>...HEAD --stat`, `git diff <base>...HEAD`,
   `git log <base>..HEAD --oneline`, or `gh pr view <n>` / `gh pr diff <n>`.
2. **Understand intent (CR1)**, then read every changed file in full context (callers, routes, schema),
   not just the hunks.
3. **Review CR2–CR6.** Run type-check, lint and tests offline for the branch if possible.
4. **Classify.** Blocking (must fix before merge), should fix, nice to have. Give a concrete fix or patch
   suggestion for each blocking item.
5. **Never** push, comment on, approve or merge the PR unless the user asks. If asked to post a
   comment, show the text first.

## Output

`OUTPUT_DIR/change-review-<branch-or-pr>.md` with verdict (✅ Approve · ⚠️ Approve with changes · ❌
Request changes), findings table (`CHG-` IDs, severity, `file:line`, issue, fix), deploy notes
(migrations, env vars, order, rollback). Add findings to `findings.json` and run `scripts/findings_convert.py`.

## Final reply

Verdict, blocking items (one line each), deploy notes, and anything to test on staging.
