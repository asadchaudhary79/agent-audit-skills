# Proposal / Statement of Work Template (client-facing)

Used by `audit-to-proposal`. Output: `25-proposal.md` in `CLIENT_REPORT_LANGUAGE`. It turns audit
findings into a priced, phased scope of work a client can approve.

## Safety rules (same as the client report — never break)

- No secrets, key names that reveal providers' secret types beyond what is needed, exploit steps,
  request examples, file paths, code, table names or internal URLs.
- Describe problems by **business impact** in plain language ("customers could be charged twice"),
  not by technique.
- Do not overstate: every item maps to real finding IDs; "Possible" findings are labelled
  "to be confirmed" and priced as an investigation.
- Do not invent prices. Use the rate and currency the user gave. If none: show **hours only** and
  leave `<rate>` placeholders, and say so in the final reply.

## Inputs

| Input | Default |
|---|---|
| `CLIENT_NAME`, `PREPARED_BY` | placeholders |
| `HOURLY_RATE`, `CURRENCY` | none → hours only |
| `CONTINGENCY` | 20% |
| `PHASES` | Phase 1 Launch blockers (P0) · Phase 2 Hardening (P1) · Phase 3 Improvements (P2/P3) |
| `VALIDITY` | 30 days |
| `PAYMENT_TERMS` | placeholder |

## Effort → hours (default mapping, adjust with evidence)

| Effort | Hours (low – high) |
|---|---|
| S | 1 – 3 |
| M | 4 – 8 |
| L | 12 – 32 |
| XL | 40 – 80 (split into smaller items where possible) |

Add for every work package: testing and review (+25% of build hours), and for each phase: deploy
and verification (2–4 h). Findings fixed together (same root cause) are **one** work package; do
not bill shared work twice. Show ranges, not single numbers.

## Document structure

```markdown
# <Project> — Proposal: Production Readiness Work
**Client:** <CLIENT_NAME> · **Prepared by:** <PREPARED_BY> · **Date:** <date> · **Valid until:** <date>

## 1. Summary
3–5 sentences: current state (from the audit verdict), what this proposal delivers, total estimate
range and timeline. One line on go-live status (🛑 / ⚠️ / ✅) today and after Phase 1.

## 2. Objectives
3–5 bullet outcomes in business terms.

## 3. Scope of work
### Phase 1 — Launch blockers (🔴 P0)
| # | Work package | Why it matters (business impact) | Refs | Hours |
|---|---|---|---|---|
(repeat per phase)

## 4. Out of scope
What is not included (e.g. new features, infrastructure outside the repository, legal compliance
sign-off, penetration test by a third party, items accepted as risk).

## 5. Assumptions and client responsibilities
Access needed, decisions needed (with finding refs), staging environment, response times,
third-party accounts, who rotates credentials.

## 6. Timeline
Phase → duration in weeks → milestone → acceptance check. A Mermaid `gantt` chart is optional.

## 7. Estimate
| Phase | Hours (low–high) | Cost (low–high) |
|---|---|---|
| Subtotal / Contingency (<CONTINGENCY>) / **Total** |

## 8. Acceptance criteria
Per phase: what "done" means (tests added, re-audit shows items Fixed in `audit-diff`, client demo).

## 9. Next steps and terms
Approval, start date, payment terms placeholder, validity.
```

## Before you finish

Re-read the document as the client: is every line understandable without technical knowledge? Does
every work package cite finding IDs in **Refs**? Do the hour totals add up? Are there any file paths,
code or secrets? Fix and re-check.
