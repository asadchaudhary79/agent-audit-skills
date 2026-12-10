# Changelog

## 1.0.0 — 2026-12-10

First release.

- 12 skills: `project-audit`, `quick-project-scan`, `security-audit`, `database-audit`,
  `payment-idempotency-audit`, `architecture-review`, `code-quality-audit`, `dependency-audit`,
  `devops-audit`, `compliance-gap-audit`, `client-readiness-report`, `change-review`.
- Shared core rules (read-only, secret masking, evidence), severity/ID/CSV format, client priority
  mapping (P0–P3).
- Read-only `recon.sh` and database introspection scripts for Postgres/Supabase, MySQL and MongoDB.
- Claude Code marketplace manifest; `npx skills` compatible layout.
- Single-prompt version in `prompts/`.

- One-command installers: `install.sh` (macOS/Linux/WSL) and `install.ps1` (Windows).
