# Report File Map (shared by all skills)

All files live in `OUTPUT_DIR` (default `docs/audit/<YYYY-MM-DD>/`). Each skill writes only its own
files and updates `00-README.md`, `findings.csv` and `AUDIT_PROGRESS.md`. Every file starts with: title,
date, commit hash, scope, and a 3–5 line **TL;DR**. Use tables for inventories, Mermaid for diagrams,
fenced code (≤ 10 lines) for evidence, and relative links between files. **No secret values anywhere.**

| File | Written by skill | Contents |
|---|---|---|
| `00-README.md` | every skill (index); `project-audit` writes the full version | Index of files, what the project is (5 lines), overall verdict ("Safe to build on" / "Build on after fixing X" / "Needs significant rework first"), health scorecard, severity counts, top 10 findings linked, "do these first" |
| `01-project-overview.md` | `project-audit`, `quick-project-scan` | Purpose, users & roles, journeys, domain, regulated data, repo facts |
| `02-tech-stack.md` | `architecture-review` | Stack table with versions, latest, status; duplicated/abandoned tools |
| `03-architecture.md` | `architecture-review` | Style, Mermaid diagrams, layering, boundaries, data flow, trust boundaries, scalability, fitness verdict |
| `04-code-structure.md` | `architecture-review` | Annotated tree, conventions, "where to add X", typing/lint stats |
| `05-code-quality.md` | `code-quality-audit` | Hotspots, duplication, dead code, TODOs, error handling, frontend notes |
| `06-data-and-database.md` | `database-audit` | Inventory, ER diagram(s), per-table matrix, confusion list, all D-sections, verdict, migration list |
| `07-api-and-integrations.md` | `security-audit` | Endpoint inventory, third-party integrations table |
| `08-security-audit.md` | `security-audit` | Summary table, SEC findings, route × guard matrix, OK list, not tested |
| `08b-payments-and-idempotency.md` | `payment-idempotency-audit` | Flow inventory + diagrams, payment flow matrix, "idempotency: Yes/Partly/No", PAY findings, staging test plan |
| `09-secrets-and-env.md` | `security-audit` | Secrets table (names only), `.env.example` completeness |
| `10-performance.md` | `code-quality-audit` | PERF findings, top 5 wins |
| `11-testing.md` | `code-quality-audit` | Test inventory, results, coverage, untested critical flows, test plan |
| `12-devops-ci-observability.md` | `devops-audit` | Local setup check, CI table, environments, containers/IaC, observability |
| `13-dependencies.md` | `dependency-audit` | Vulnerabilities, outdated, licences, supply chain, upgrade plan |
| `14-compliance-privacy.md` | `compliance-gap-audit` | Regimes + why, data map, control tables, privacy findings |
| `15-tech-debt-register.md` | `code-quality-audit` (others append) | All debt items sorted by impact ÷ effort |
| `16-action-plan.md` | `project-audit` (others append their items) | "Rotate now / today", "This week", "Next 2–4 weeks", "Backlog"; owner placeholder; effort; deploy checklist; refactors before new features |
| `17-onboarding-guide.md` | `project-audit`, `quick-project-scan` | How to run locally (verified), key concepts, glossary, gotchas, open questions for previous team/client |
| `18-client-production-readiness-report.md` | `client-readiness-report` | Client-facing report (see `client-report-template.md`) |
| `change-review-<branch-or-pr>.md` | `change-review` | Pre-merge review of a diff/PR |
| `findings.csv` | every skill | One row per finding (see `findings-format.md`) |
| `AUDIT_PROGRESS.md` | every skill | Working checklist; all items ticked, N/A, or not tested |

## Health scorecard areas

Security · Payments & idempotency (or N/A) · Database design · Architecture · Code quality · Type
safety · Performance · Testing · CI/CD & ops · Observability · Documentation · Dependency health ·
Compliance readiness. Score 1–5 with one-line justification each.
