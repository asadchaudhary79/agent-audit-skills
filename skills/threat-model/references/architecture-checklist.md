# Architecture, Tech Stack & Code Structure Checklist

## Recon (do first)

- Read README, CLAUDE.md, AGENTS.md, CONTRIBUTING, `docs/`, ADRs, CHANGELOG, manifests, CI files,
  Dockerfiles, IaC. Note where docs disagree with code.
- Git facts: branch + commit, default branch, first-commit date, commit count, active contributors in
  the last 90 days (count only in client-facing output), tags/releases, submodules, LFS, monorepo?
- Size: LOC by language (`tokei`/`cloc`/`scc`), packages/apps, biggest files, generated/vendored code to
  exclude.
- Product: what it does, users and roles, main journeys, domain (SaaS, healthcare, fintech, e-commerce,
  marketplace, AI…), regulated data handled (PHI, PCI, PII, children's data).
- Run what is safe offline: install, type-check, lint, build, unit tests. Record exact commands and
  pass/fail + counts.

## T. Tech stack

- **T1** For every layer: technology + exact version (from the **lockfile**, not ranges) + where it is
  configured. Layers: runtime/language (+ version file), framework, UI library, styling, state
  management, forms/validation, ORM/query layer, database(s), cache, queue, search, storage, auth,
  email/SMS/push, payments, AI/LLM providers, analytics, error tracking, logging, feature flags,
  hosting/deploy target, CDN/proxy, CI/CD, IaC, mobile stack.
- **T2** Version health per major dependency: current vs latest stable, EOL/LTS status, majors behind,
  pending breaking upgrades. (Check registries/docs; if offline, say so.)
- **T3** Duplicated/conflicting tools: two date libs, two HTTP clients, two state managers, two UI kits,
  mixed package managers, multiple lockfiles.
- **T4** Risky/abandoned choices: unmaintained packages, single-maintainer critical libs, forks,
  git-URL dependencies, local patches (`patch-package`).

## R. Architecture

- **R1** Style: monolith / modular monolith / microservices / serverless / BaaS-heavy / monorepo
  (turbo/nx/pnpm workspaces). Rendering model (SSR/SSG/ISR/SPA/RSC) for web.
- **R2** Mermaid diagrams that render: (a) system context — users, app, external services;
  (b) containers/components — apps, services, DBs, queues, storage; (c) a `sequenceDiagram` of the most
  important flow; (d) high-level `erDiagram` of main entities.
- **R3** Layering: business logic separated from transport (routes/controllers) and data access? Where
  does validation happen? Where do auth checks happen? One consistent pattern or one per feature?
- **R4** Coupling: circular imports (`madge --circular`, `dependency-cruiser`), god modules, `utils`
  dumping grounds, cross-feature imports breaking boundaries, client code importing server-only code.
- **R5** Configuration: how env/config is loaded, validated (zod/envalid/pydantic), typed; dev vs
  staging vs prod differences; feature flags.
- **R6** State & data flow: caching and revalidation, background jobs, idempotency, eventual
  consistency, transactions.
- **R7** Multi-tenancy model: how the tenant is resolved and where isolation is enforced.
- **R8** Scalability limits by design: in-memory state (sessions, rate limits, caches) that breaks with
  > 1 instance; single points of failure; long synchronous work in the request path; filesystem writes
  on ephemeral hosts.
- **R9** Architecture fitness verdict: **keep** (good), **change before adding features**, **risk in
  6–12 months**.

## S. Code structure & conventions

- **S1** Annotated folder tree (2–3 levels) explaining what lives where, plus a "where to add X" guide:
  new page, API route, DB table/migration, background job, test, env var.
- **S2** Naming conventions; organisation by feature vs by type; consistency across modules.
- **S3** Type strictness with numbers: `strict` flags, count of `any`, `@ts-ignore`/`@ts-expect-error`,
  `eslint-disable`, `# type: ignore`, `noqa`.
- **S4** Lint/format setup, whether it passes, pre-commit hooks.
- **S5** Shared components/design system reused or copy-pasted; duplicate UI implementations.

## Output

- Tech stack table: `layer | technology | version | latest | status (OK/outdated/EOL) | configured in`.
- The four Mermaid diagrams.
- Folder tree + "where to add X".
- `ARCH-` findings in the standard template, and the fitness verdict.
