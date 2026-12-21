---
layout: ../../layouts/DocsLayout.astro
title: Re-audits and parallel runs
description: Re-check only what changed since the last audit, compare results over time, and split big repositories across sub-agents.
editPath: src/pages/docs/re-audits.md
---

## Incremental re-audit

Ask for it in plain language:

```text
Re-audit since docs/audit/2026-11-30. Only review what changed.
```

Under the hood the skill runs:

```bash
python3 audit_diff.py --changed-since docs/audit/2026-11-30
```

It reads the commit recorded in the old audit and lists the files changed since then (committed and uncommitted), plus the old open findings in those files. The agent audits those files fully and re-verifies the other old findings with `verify_findings.py` instead of reading the whole repository again.

## Compare two audits

```bash
python3 audit_diff.py docs/audit/2026-11-30 docs/audit/2026-12-21
```

Writes `audit-diff.md` and `audit-diff.json` with five groups, matched by fingerprint:

| Group | Meaning |
|---|---|
| **Fixed** | Open before, gone or fixed now |
| **Still open** | Open in both |
| **New** | Only in the new audit |
| **Regressed** | Fixed before, open again |
| **Accepted** | Moved to accepted risk |

The [client report](/docs/client-report/) uses it for its "Progress since the last review" section.

## Parallel sub-agents

For large repositories, `project-audit` can split the work if your agent supports sub-agents (Claude Code does):

```text
Full project audit in parallel mode.
```

Each sub-agent takes an area (security, database, payments, quality, DevOps…) and writes its own `findings.<area>.json`. Then:

```bash
python3 findings_convert.py docs/audit/2026-12-21 --merge
```

merges them, removes duplicates by fingerprint (keeping the higher severity), renumbers colliding IDs and moves the partial files to `partials/`. Verification and conversion run once on the merged file.
