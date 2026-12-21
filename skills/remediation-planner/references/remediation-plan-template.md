# Remediation Plan and Fix Workflow

Used by `remediation-planner`. Input: an existing audit folder with `findings.json` (or
`findings.csv`). Output: `24-remediation-plan.md` and, only when the user asks for fixes, one git
branch per fix plus `24-remediation-log.md`.

## 1. Modes

| Mode | Trigger words | What happens |
|---|---|---|
| `plan` (default) | "plan the fixes", "what order should we fix", "remediation plan" | Read-only. Writes `24-remediation-plan.md`. No code changes. |
| `fix` | "fix SEC-003", "fix the P0s", "start fixing", "apply the plan" | Implements the named findings, one branch each, following section 4. |

If the request is ambiguous, use `plan` and offer `fix`. `fix` mode overrides the report-only rule
only for the findings the user named (or the group they named, e.g. "all P0"). It still asks before
any database migration on a shared database, dependency upgrade, secret rotation or deploy-affecting
change, and never commits to the default branch, pushes, opens PRs or merges unless asked.

## 2. Building the plan

1. Load findings with status `open` or `needs-verification`. Skip `fixed`, `accepted-risk`,
   `wont-fix`. Re-run `scripts/verify_findings.py` first: a finding whose evidence no longer matches
   the code is listed under **Already changed — re-check** instead of being planned.
2. Group into **fix units**: findings that share a root cause or a file are fixed together
   (e.g. one `requireOwner()` helper fixes three IDOR findings). Each unit gets an ID `FIX-01`, `FIX-02`…
3. Order units by: (a) "Rotate now" secrets first (rotation is the user's action; the code fix is to
   stop the leak), (b) client priority P0 → P3, (c) dependencies between units (a shared auth helper
   before the routes that use it; a schema constraint before code that relies on it), (d) effort,
   smallest first within the same priority.
4. For each unit write:

```markdown
### FIX-03 · 🔴 P0 · Enforce order ownership (fixes SEC-001, TEN-002)
- **Change:** what to change, where (files), and the approach in 2–4 lines.
- **Test first:** the failing test to write (name, what it asserts) — it must fail before the fix.
- **Verify:** commands to run (type-check, lint, tests) and the manual/staging check.
- **Risk & rollback:** what could break; how to revert; feature flag if needed.
- **Needs approval:** migration / dependency upgrade / secret rotation / none.
- **Depends on:** FIX-01 · **Effort:** S · **Branch:** `fix/sec-001-order-ownership`
```

5. End with: a **sequence table** (`order | FIX | findings | priority | effort | depends on |
   approval needed`), a **milestones** view (Today / This week / Next 2–4 weeks / Backlog), and the
   list of findings **not planned** with the reason (accepted risk, needs client decision, outside the
   repository).

## 3. Test strategy per fix type

| Fix type | Minimum test |
|---|---|
| Authorization / IDOR / tenant isolation | Two users (or tenants): B gets 404/403 on A's object, A still gets 200 |
| Input validation / injection | Malicious input is rejected or treated as data; normal input still works |
| Payments / idempotency | Same request or webhook twice → one effect; amount comes from the server |
| Secrets | Secret no longer in client bundle / repo; app reads it from env; a startup check fails if missing |
| Database constraint | Migration applies on a copy; duplicate/invalid insert fails; existing data checked first |
| Performance | Query has LIMIT/index; a test or `EXPLAIN` on local data shows the plan change |
| Accessibility | Component test asserts role/name/label; keyboard interaction works |

If the project has no test setup, the first unit is "add the minimal test harness" (one command,
one example test) and say so.

## 4. Fix workflow (fix mode only)

For each unit, in order:

1. Make sure the working tree is clean. If not, stop and ask.
2. `git switch -c fix/<finding-id>-<slug>` from the branch the user is on.
3. Write the failing test; run it and record that it fails.
4. Make the smallest change that fixes the root cause; follow the project's style.
5. Run the test (now passing), then type-check, lint and the full test suite offline.
6. Commit on the fix branch only, with message `fix(<area>): <title> (<finding ids>)`.
7. Update the finding: `status: "fixed"` only if tests pass; add a `verification` note with the
   commands run. Otherwise keep `open` and explain what blocked it.
8. Append to `24-remediation-log.md`: unit, branch, files changed, test added, commands and results.
9. Switch back to the starting branch before the next unit, so fixes stay independent.

Stop after the requested units, or immediately if a test unrelated to the fix starts failing.
Never weaken, skip or delete an existing test to make a fix pass.

## 5. Final reply

Plan mode: number of units, the first five in order with effort, and what needs the user's approval.
Fix mode: per unit — branch, test added, result (fixed / blocked and why); then the commands to
review (`git log --oneline <base>..fix/...`, `git diff <base>...fix/...`) and a reminder to run
`audit_diff.py` after merging to confirm the fixes.
