---
layout: ../../layouts/DocsLayout.astro
title: Troubleshooting
description: Fixes for the problems people hit most often when installing or running the skills.
editPath: src/pages/docs/troubleshooting.md
---

## The agent doesn't use the skill

- **Restart the agent** after installing. Most agents load skills at start-up.
- **Check the folder.** Make sure the skill folders sit directly in your agent's skills directory, for example `~/.claude/skills/security-audit/SKILL.md`. See [where the skills go](/docs/installation/#where-the-skills-go).
- **Name the skill** in your request: *"Use the database-audit skill on this repo."*
- **Install with `npx skills`.** It follows each agent's current folder if your agent has moved it.

## "python3: command not found"

The helper scripts need Python 3.9 or newer. Without Python the skills still run: the agent writes `findings.csv` directly and says that verification was skipped. Install Python from [python.org](https://www.python.org/downloads/) for verified findings and SARIF.

## Prescan says a scanner is "not installed"

That's fine. The prescan runs whatever is installed and skips the rest. Install [Semgrep](https://semgrep.dev/docs/getting-started/) and [gitleaks](https://github.com/gitleaks/gitleaks) for the biggest gain. See [Prescan and scanners](/docs/prescan/).

## Dependency CVEs were "not run (offline)"

CVE scanners send package names and versions to public databases, so they only run when you agree. Say *"you can use the network for dependency checks"*, or run `prescan.py --allow-network` yourself.

## A finding is marked `needs-verification`

`verify_findings.py` couldn't find the quoted code at that `file:line`. Either the code changed since the audit or the agent got the location wrong. Open the file, check, and fix the location, or ask the agent to re-verify. See [Verification](/docs/verification/).

## The audit stopped halfway

Large repositories can exceed one session. Every skill keeps `AUDIT_PROGRESS.md`, so you can resume:

```text
Read docs/audit/2026-12-21/AUDIT_PROGRESS.md and continue.
```

For big repos, run one skill or one phase per session, or use [parallel mode](/docs/re-audits/#parallel-sub-agents).

## The installer fails on Windows

- Run PowerShell (not cmd.exe). If scripts are blocked, run `Set-ExecutionPolicy -Scope Process Bypass` first in that window.
- Or use `npx skills add asadchaudhary79/agent-audit-skills --skill '*'`.
- Or use Git Bash with the bash installer.

## I want the report in another language

Say it in the request: *"Report in Roman Urdu, client report in English."* Code, paths and identifiers stay in English. See [Asking and options](/docs/usage/).

## Still stuck?

[Open an issue](https://github.com/asadchaudhary79/agent-audit-skills/issues/new) with the agent you used, the skill, what you expected and what happened. Never paste secrets or private code.
