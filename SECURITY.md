# Security Policy

## Supported versions

Only the latest release on `main` receives fixes.

## Reporting a vulnerability

Please **do not open a public issue** for security problems. Use GitHub's private
[security advisory form](https://github.com/asadchaudhary79/agent-audit-skills/security/advisories/new)
to report:

- a skill instruction that could make an agent leak secrets, run destructive commands, write to
  production, or follow untrusted instructions (prompt injection);
- a problem in `install.sh` / `install.ps1` or the helper scripts;
- anything else that weakens the safety rules in `shared/core-rules.md`.

You should get a reply within 5 working days. Please include the agent you used, the skill, and
steps to reproduce. Never include real secrets or private code.

## Scope notes

- `fixtures/` contains **intentionally vulnerable** demo code with fake keys. Bugs in it are expected
  and are not vulnerabilities in this project.
- Audit reports produced by these skills are the user's responsibility to review before sharing.

## Design principles we keep

- Skills are report-only by default and treat every environment as production.
- Skills never print secret values, never ask users to paste credentials into chat, and never pipe
  remote scripts into a shell.
- Helper scripts are read-only and make no network calls by default. `prescan.py --allow-network` runs
  dependency CVE scanners that send package names and versions (never code) to public databases,
  only when the user agrees.
