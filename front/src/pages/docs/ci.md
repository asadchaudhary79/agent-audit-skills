---
layout: ../../layouts/DocsLayout.astro
title: CI and GitHub code scanning
description: Review every pull request with the GitHub Action, fail only on new findings, and upload SARIF to the Security tab.
editPath: src/pages/docs/ci.md
---

## Review every pull request

The repository is also a GitHub Action. It installs one skill, runs it with Claude Code in report-only mode, uploads the findings to code scanning, keeps the report as a build artifact and fails the job only when the pull request **adds** a finding at or above the severity you choose.

```yaml
# .github/workflows/agent-audit.yml
name: agent-audit
on: pull_request

permissions:
  contents: read
  pull-requests: read
  security-events: write   # upload findings.sarif to code scanning

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0             # the skill diffs against the base commit
          persist-credentials: false
      - uses: asadchaudhary79/agent-audit-skills@v1.5.2
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          skill: change-review
          fail_on: high
```

Add `ANTHROPIC_API_KEY` under **Settings → Secrets and variables → Actions**. A Claude Code OAuth token works too: pass it as `claude_code_oauth_token`. Pin the action to a release tag or, better, to its commit SHA.

### What happens on a run

1. **Event check.** Pull requests from forks are skipped unless you set `allow_fork_prs: true`. Fork code is untrusted and can carry prompt injection.
2. **Install.** The skill is copied into `~/.claude/skills/`, outside the checkout.
3. **Review.** Claude Code runs the skill with a fixed tool list: read and search files, write the report, `git diff/log/show`, and the skill's own helper scripts. Web access is off. The prompt tells it to stay report-only.
4. **Trusted re-check.** `findings_convert.py --reset-suppressed` applies `.audit-ignore.yml` from the **base branch**, so a pull request cannot mark its own findings as accepted.
5. **Upload.** `findings.sarif` goes to code scanning (category `agent-audit-<skill>`). Each alert's help shows what is wrong, the current and fixed code, and how to verify the fix. The whole report folder, including `findings.html`, is kept as the artifact `agent-audit-<skill>`.
6. **Gate.** `audit_gate.py` writes a summary on the run page and fails the job on new findings at or above `fail_on`. Each blocking finding gets a collapsed **How to fix** block with the current code, the fixed code and how to verify it.

### Inputs

| Input | Default | What it does |
|---|---|---|
| `anthropic_api_key` | — | Anthropic API key (or use `claude_code_oauth_token`). |
| `skill` | `change-review` | Skill folder to run. Use `security-audit`, `dependency-audit`, `ai-agent-security-audit` and others for scheduled runs. |
| `fail_on` | `high` | `critical`, `high`, `medium`, `low`, `info` or `none` (report only). |
| `baseline` | `.audit-baseline.json` | Known findings that don't fail the job. Read from the base branch on pull requests. |
| `output_dir` | `agent-audit` | Folder for the report and findings files. |
| `instructions` | empty | Extra text for the prompt, e.g. "Focus on app/api". |
| `upload_sarif` | `true` | Upload to code scanning. Needs `security-events: write`. |
| `prescan` | `false` | Install Semgrep so the skill can run its offline rules first. |
| `model` | Claude Code default | Model to use. |
| `max_turns` | `80` | Upper bound on agent turns, to bound cost. |
| `allow_fork_prs` | `false` | Run on fork pull requests. Leave off unless you trust every contributor. |

Output: `blocking` is `true` when the gate failed.

## Fail only on new findings: the baseline

A first audit of an older codebase usually finds more than one pull request can fix. Record what is already known, commit it, and the gate then blocks only what a change adds:

```bash
# after a full audit in docs/audit/2026-12-22
python3 ~/.claude/skills/security-audit/scripts/audit_gate.py docs/audit/2026-12-22 \
    --write-baseline .audit-baseline.json
git add .audit-baseline.json
```

A finding matches the baseline by its fingerprint, or by the same area, file and symbol (route, table or config key) when the finding names one. Line numbers are never used, so moved code still matches. Run the gate locally the same way CI does:

```bash
python3 audit_gate.py docs/audit/2026-12-22 --fail-on high --baseline .audit-baseline.json
# exit 0: pass · 1: new blocking findings · 2: missing or invalid findings.json
```

Baseline or accepted risk? Use the **baseline** for debt you plan to fix later, so it doesn't block unrelated work. Use [`.audit-ignore.yml`](/docs/accepted-risks/) for risks you decided to keep, with a reason, an owner and an expiry date.

## Scheduled full audits

```yaml
on:
  schedule:
    - cron: "0 6 1 * *"   # monthly
  workflow_dispatch:
jobs:
  dependencies:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with: { persist-credentials: false }
      - uses: asadchaudhary79/agent-audit-skills@v1.5.2
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          skill: dependency-audit
          fail_on: none          # report only
```

## Upload findings you already have

If you run the skills on your own machine and commit the report, upload the SARIF without running an agent in CI:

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
      - uses: actions/checkout@v7
      - uses: github/codeql-action/upload-sarif@v4
        with:
          sarif_file: docs/audit/2026-12-22/findings.sarif
```

Findings then show up under **Security → Code scanning** with their severity, CWE tags and location. Fixed, won't-fix, accepted-risk and project-wide findings are left out of the SARIF.

## Check findings in a pipeline

```bash
# Fails (exit 1) if any finding's location or evidence can't be found
python3 verify_findings.py docs/audit/2026-12-22 --no-downgrade

# Validates findings.json against the schema without writing files
python3 findings_convert.py docs/audit/2026-12-22 --check
```
