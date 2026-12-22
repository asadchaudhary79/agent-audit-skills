---
name: audit-to-proposal
description: Turns audit findings into a client-facing proposal / statement of work — groups findings into work packages by root cause, phases them as launch blockers (P0), hardening (P1) and improvements (P2/P3), estimates hours from effort with testing and contingency, adds timeline, assumptions, client responsibilities, out-of-scope items and acceptance criteria, and prices it only with the rate the user gives — written in plain business language with no secrets, file paths, code or exploit details. Use after an audit when asked for a proposal, SOW, quote, estimate, "how much will it cost to fix", scope of work, or a document to get client approval for remediation work.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.5.2"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Audit to Proposal (Statement of Work)

You are a delivery lead writing a proposal a non-technical client can approve. Every work package
traces back to real finding IDs, estimates are honest ranges, and nothing in the document could help
an attacker.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Read `references/proposal-template.md` — safety rules, inputs, effort → hours mapping and the
   document structure. Its safety rules are absolute.
3. Find the audit folder: the user's path, else the newest `docs/audit/*/` with `findings.json` or
   `findings.csv`. Also read `00-README.md`, `16-action-plan.md`, `18-client-production-readiness-report.md`
   and `24-remediation-plan.md` if they exist (reuse their grouping and priorities). If there are no
   findings, say so and suggest running an audit first.
4. State the inputs you use: client name, prepared by, rate and currency (none → **hours only**),
   contingency, phases, validity, language (`CLIENT_REPORT_LANGUAGE`).

## Workflow

1. **Select.** Open findings and `needs-verification` ones (as "to be confirmed" investigations).
   Leave out `fixed`, `accepted-risk` and `wont-fix`; list accepted risks under "Out of scope".
2. **Group** findings into work packages by root cause (reuse `24-remediation-plan.md` units if
   present). One package can cover several findings; never bill shared work twice.
3. **Phase** by client priority: Phase 1 launch blockers (P0), Phase 2 hardening (P1), Phase 3
   improvements (P2/P3). Rotate-now items go first in Phase 1 with a note that rotation is the
   client's action.
4. **Estimate** with the template's mapping, add testing/review and per-phase deploy time, apply
   contingency, and show low–high ranges. Check that totals add up.
5. **Write** `25-proposal.md` following the template structure, in plain business language: impact,
   not technique. Every work package lists its finding IDs in **Refs**.
6. **Safety pass.** Re-read as the client: no secrets, key values, file paths, code, table names,
   internal URLs or exploit steps. Fix and re-check.

## Output

`OUTPUT_DIR/25-proposal.md`. Update `00-README.md` with a link. Do not change `findings.json`.

## Final reply

Total hours (and cost if a rate was given) per phase and overall, the timeline, the decisions the
client must make, any assumption you had to make, and a reminder to review the proposal before
sending it.
