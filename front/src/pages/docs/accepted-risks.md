---
layout: ../../layouts/DocsLayout.astro
title: Accepted risks
description: Record a known trade-off once, with a reason and an expiry date, so it stops showing up as open.
editPath: src/pages/docs/accepted-risks.md
---

Create `.audit-ignore.yml` at the root of the audited repository:

```yaml
- fingerprint: 3f9a1c2b7d4e5f60      # from findings.json (preferred)
  reason: Health endpoint is intentionally public and returns no data.
  owner: platform-team
  expires: 2027-06-30               # comes back as open after this date

- id: SEC-004                        # or match by id…
  path: app/api/health/route.ts      # …or by path
  reason: Rate limiting is handled at the CDN.
  owner: infra
  expires: 2027-03-31
```

## What happens

When `findings_convert.py` runs:

- matching findings get `status: accepted-risk` and a `suppressed` block with your reason;
- they are **left out of SARIF**, so GitHub stops flagging them;
- reports list them in an **Accepted risks** table, so they stay visible;
- **expired** entries are ignored, and the finding comes back as open;
- entries **without a reason** are not applied.

## Prefer fingerprints

A fingerprint is a short hash of the finding's area, first file, symbol and title words. It survives line moves and renumbering, so it keeps matching across re-audits. Copy it from `findings.json`.

<div class="callout warn"><b>Only people accept risks</b><p>The skills never add entries to this file themselves. Accepting a risk is a decision for your team.</p></div>
