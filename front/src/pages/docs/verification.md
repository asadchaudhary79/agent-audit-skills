---
layout: ../../layouts/DocsLayout.astro
title: Verification and false positives
description: Two checks keep reports honest. The agent tries to prove each serious finding wrong, then a script checks every location against the code.
editPath: src/pages/docs/verification.md
---

## The false-positive gate

Before a Medium, High or Critical finding goes into a report:

1. **List what would make it false**, for example an auth check in `middleware.ts` whose matcher covers the route, an RLS policy, the ORM parameterising the value, validation at the edge, or the endpoint not being deployed.
2. **Look for each one** in the code.
3. **Record the result** in the finding's `refutation` block:
   - `stands`: nothing blocks it; severity stays;
   - `downgraded`: a partial control exists; severity goes down, with the reason;
   - `refuted`: a control fully blocks it; it is **not** reported as a finding.
4. **Independent check:** if the agent can start sub-agents, each High or Critical finding goes to a fresh sub-agent that sees only the claim and the location, and tries to prove it wrong.

## The severity rubric

Severity isn't a feeling. The rubric gives decision questions, calibration examples, CVSS 4.0 vectors, and a table that maps each area to **OWASP Top 10:2025** and **CWE**. ASVS 5.0 IDs are added only when the exact requirement is certain, because a wrong ID is worse than none.

## verify_findings.py

After the review, the script checks every finding location:

- the file exists, relative to the repository root;
- the line number is inside the file;
- `evidence.snippet` appears within ±6 lines of that line (ignoring whitespace);
- no evidence field looks like a secret (live Stripe keys, AWS keys, private keys, GitHub and Slack tokens, JWTs, connection strings with passwords, Google API keys).

```bash
python3 verify_findings.py docs/audit/2026-12-21
```

Failed findings are set to `needs-verification` and the script exits with code 1. Useful flags:

| Flag | Effect |
|---|---|
| `--fix-lines` | Update the line number when the snippet is found nearby |
| `--no-downgrade` | Report problems without changing statuses |
| `--window N` | Search N lines around the reported line (default 6) |

<div class="callout note"><b>Why this matters</b><p>Language models sometimes report a believable bug at a line that doesn't contain it. Verification catches that before anyone reads the report.</p></div>
