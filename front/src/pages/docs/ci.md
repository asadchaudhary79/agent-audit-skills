---
layout: ../../layouts/DocsLayout.astro
title: CI and GitHub code scanning
description: Upload findings to the GitHub Security tab, and use the helpers in CI.
editPath: src/pages/docs/ci.md
---

## Upload findings.sarif

`findings.sarif` is SARIF 2.1.0, validated against the official schema. Upload it with GitHub's action:

```yaml
name: audit-findings
on:
  push:
    paths: ['docs/audit/**']
permissions:
  contents: read
  security-events: write
jobs:
  upload:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: github/codeql-action/upload-sarif@v4
        with:
          sarif_file: docs/audit/2026-12-21/findings.sarif
```

Findings then show up under **Security → Code scanning**, with their severity, CWE tags and location. Fixed, won't-fix, accepted-risk and project-wide findings are left out of the SARIF.

## Check findings in a pipeline

```bash
# Fails (exit 1) if any finding's location or evidence can't be found
python3 verify_findings.py docs/audit/2026-12-21 --no-downgrade

# Validates findings.json against the schema without writing files
python3 findings_convert.py docs/audit/2026-12-21 --check
```

## Review every pull request

Run `change-review` locally or in an agent-enabled CI job on each branch. It writes `change-review-<branch>.md` with a merge verdict, covering new routes and inputs, authorization, migrations, payments and deploy order.
