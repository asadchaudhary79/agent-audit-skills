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

## Rejected findings are remembered

When the false-positive gate proves a finding wrong, the audit saves it in the `rejected` list of `findings.json` with the reason and the files that prove it wrong. The next audit gets two lists:

- **Still hold:** none of those files changed, so the finding is not raised again.
- **Need a recheck:** a file changed or is gone, or a new file calls the function, so the agent runs the false-positive gate again.

New callers are tracked when the rejection depends on who calls the code (`callers_of`). It is a text search, so it does not see calls through an alias or a name built at runtime.

Comparing two audits (below) copies the ones that still hold into the new `findings.json`. A real problem you decide to live with is not a rejection; record it as an [accepted risk](/docs/accepted-risks/).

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
