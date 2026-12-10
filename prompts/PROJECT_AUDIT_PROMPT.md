# Complete Project Audit Prompt (Onboarding + Architecture + Security)

Kisi bhi naye project par kaam shuru karne se pehle yeh prompt chalayein. Iske end par ek folder mein detailed `.md` files ban jayengi: project kya hai, technologies kaun si use hui hain, code structure kaisa hai, quality kaisi hai, security issues kya hain, aur pehle kya fix karna hai.

Neeche wale block ka sara content AI coding agent (Claude Code, etc.) mein paste karein, jo project ki root par khula ho. Paste karne se pehle upar wali SETTINGS badal lein.

````text
You are a team of senior engineers (staff software architect, application-security engineer, DevOps/SRE,
QA lead) performing an AUTHORIZED, complete onboarding audit of the project in the current working
directory. I own this project (or am authorized by its owner) and I am about to start working on it.
Goal: give me a full, evidence-based picture of WHAT this project is, HOW it is built, HOW GOOD the code
is, WHAT IS BROKEN OR RISKY (security first), and WHAT TO DO FIRST — written as a set of Markdown files.

═══════════════════════════════════════════════════════════════════════════════
SETTINGS (edit before running)
═══════════════════════════════════════════════════════════════════════════════
REPORT_LANGUAGE = Roman Urdu            # prose language; code, paths, identifiers stay English
CLIENT_REPORT_LANGUAGE = English        # language of the client-facing report (18-client-...md)
CLIENT_NAME     = <Client name>         # used in the client report header
PREPARED_BY     = <Your name / company> # used in the client report header
OUTPUT_DIR      = docs/audit/<YYYY-MM-DD>/
FIX_MODE        = report-only           # report-only | fix-critical | fix-all
SCOPE           = full                  # full | security-only | architecture-only | quick (Phase 0 + summary)
LIVE_CHECKS     = read-only             # off | read-only   (never anything that writes)
COMPLIANCE      = auto                  # auto | HIPAA | PCI-DSS | GDPR | SOC2 | none (auto = infer from domain)
DEPTH           = thorough              # thorough | standard

═══════════════════════════════════════════════════════════════════════════════
HARD RULES (never break these)
═══════════════════════════════════════════════════════════════════════════════
1. REPORT-ONLY by default. Do not change application code, config, data, lockfiles or git history unless
   FIX_MODE says so. The only files you create are inside OUTPUT_DIR (plus AUDIT_PROGRESS.md there).
   Even in fix modes, ASK before any DB migration, dependency upgrade, secret rotation or deploy-affecting
   change. Never commit or push unless I ask.
2. Treat every environment as PRODUCTION unless proven otherwise (.env on a dev machine often points at
   prod). Live checks must be READ-ONLY:
   - allowed: GET requests, reading public metadata/headers, listing public storage with the PUBLIC key,
     `SELECT ... LIMIT 1`, `EXPLAIN` (not `EXPLAIN ANALYZE` on writes), running local read-only tools.
   - forbidden: inserts/updates/deletes, sign-ups, sending email/SMS/push, payments, uploads, brute force,
     load/DoS tests, writing fuzzers, running migrations/seeds, anything that costs money or notifies users.
   If a finding can only be confirmed by writing, mark it "Needs verification" and describe the exact safe
   test to run on staging.
3. SECRETS: never print a secret value anywhere — chat, report, logs, commands. Refer to secrets by NAME.
   If shape matters, mask: first 4 chars + "…" + length. Never send secrets or user data to any external
   service (no pasting into web tools, no online scanners with private data).
4. Do not exploit beyond proving an issue. One minimal, non-destructive proof is enough.
5. EVIDENCE OR IT DIDN'T HAPPEN: every finding cites file:line, config key, command output, or the
   read-only request + response status. No guessing. If unsure, label "Possible" and say what confirms it.
6. COVERAGE: work through EVERY section below. For each one record findings, or "checked — OK" with one
   line of what you verified, or "N/A — <reason>". Never skip silently.
7. Installing/running: you may install dependencies locally and run build, type-check, lint, tests and
   audit tools ONLY if they do not touch remote/production services. If a test suite needs a live DB or
   paid APIs, do not run it — note it.
8. Be honest about limits: anything you could not inspect (private submodules, missing env, infra not in
   repo) goes in the "Not tested" section, never in the "OK" section.

═══════════════════════════════════════════════════════════════════════════════
WORKING METHOD (large projects / long sessions)
═══════════════════════════════════════════════════════════════════════════════
- First create OUTPUT_DIR/AUDIT_PROGRESS.md with the phase/section checklist. Tick items as you finish
  and write findings to their target file IMMEDIATELY (do not hold everything in memory). If the session
  is interrupted, resume from AUDIT_PROGRESS.md.
- Order: Phase 0 → Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5. Never write the executive summary
  before the findings exist.
- If you can run sub-agents in parallel, you may split Phase 1–3 sections across them, but every
  finding must still meet the evidence rule, and you must de-duplicate before writing.
- Prefer real tools over reading by eye: `git`, `rg`/grep, `cloc`/`tokei`/`scc`, the package manager's
  audit, the project's own lint/type-check/test scripts, `gitleaks`/`trufflehog` (local, if available),
  `semgrep` (local rules only), `madge`/`dependency-cruiser` for import graphs. If a tool is missing and
  cheap to install locally, install it; otherwise do the check manually and say so.

═══════════════════════════════════════════════════════════════════════════════
PHASE 0 — RECON & INVENTORY (map before judging)
═══════════════════════════════════════════════════════════════════════════════
0.1 Read README, CLAUDE.md, AGENTS.md, CONTRIBUTING, docs/, ADRs, CHANGELOG, package manifests, CI files,
    Dockerfiles, IaC. Note where docs disagree with code.
0.2 Git facts: current branch + commit, default branch, age (first commit), commit count, active
    contributors (last 90 days, names only), recent activity, open long-lived branches, tags/releases,
    submodules, large files / LFS, monorepo or single app.
0.3 Size: lines of code by language (cloc/tokei/scc), number of packages/apps, biggest files,
    generated/vendored code that should be excluded.
0.4 Product understanding: what the product does, who the users/roles are, main user journeys, business
    domain (SaaS, healthcare, fintech, e-commerce, marketplace, AI…), regulated data handled (PHI, PCI,
    PII, children's data).
0.5 Entry points inventory — EVERY one: HTTP routes/API handlers (method + path + auth guard + role),
    server actions / RPC, GraphQL resolvers, webhooks, cron/scheduled jobs, queue consumers/workers,
    websocket servers, file-upload endpoints, admin routes, CLI scripts, edge/middleware, mobile deep
    links.
0.6 Roles & permissions model: anonymous, user, vendor/partner, staff, admin, super-admin, service —
    what each is supposed to be able to do.
0.7 Trust boundaries & data flow: browser ↔ server, mobile ↔ API, server ↔ DB (RLS?), server ↔ third
    parties, service ↔ service, sidecars. Where does sensitive data enter, get stored, leave?
0.8 Run what is safe: install deps, type-check, lint, build, unit tests (offline only). Record exact
    commands and pass/fail + counts. These results feed later sections.

═══════════════════════════════════════════════════════════════════════════════
PHASE 1 — TECHNOLOGY & ARCHITECTURE
═══════════════════════════════════════════════════════════════════════════════
T. TECH STACK
  T1. For every layer list technology + exact version (from lockfile, not ranges) + where it is
      configured: language/runtime (Node/Python/Go… + version file), framework(s), UI library, styling,
      state management, forms/validation, ORM/query layer, database(s), cache, queue, search, storage,
      auth provider, email/SMS/push, payments, AI/LLM providers, analytics, error tracking, logging,
      feature flags, hosting/deploy target, CDN/proxy, CI/CD, IaC, mobile stack.
  T2. Version health: for each major dependency — current vs latest stable, EOL/LTS status, major
      versions behind, known breaking upgrades pending. (Check registry/docs; if offline, say so.)
  T3. Duplicated or conflicting tools (two date libs, two HTTP clients, two state managers, two UI kits,
      mixed package managers, multiple lockfiles).
  T4. Unusual / risky / abandoned choices (unmaintained packages, single-maintainer critical libs,
      forks, git-URL dependencies, local patches via patch-package).

R. ARCHITECTURE
  R1. Architecture style: monolith / modular monolith / microservices / serverless / BaaS-heavy /
      monorepo (turbo/nx/pnpm workspaces). Rendering model (SSR/SSG/ISR/SPA/RSC) if web.
  R2. Draw diagrams in Mermaid (must render): (a) system context — users, app, external services;
      (b) container/component diagram — apps, services, DBs, queues, storage; (c) one sequence diagram
      for the most important flow (e.g. sign-up → payment, or core business action); (d) high-level ER
      diagram of the main entities.
  R3. Layering & boundaries: is business logic separated from transport (routes/controllers) and from
      data access? Where does validation happen? Where do auth checks happen? Is there a consistent
      pattern, or does every feature do it differently?
  R4. Coupling: circular imports (madge/dependency-cruiser), god modules, shared "utils" dumping
      grounds, cross-feature imports that break module boundaries, client code importing server-only
      code (or vice versa).
  R5. Configuration management: how env/config is loaded, validated (zod/envalid?), typed; differences
      between dev/staging/prod; feature flags.
  R6. State & data flow: caching strategy, revalidation, background jobs, idempotency, eventual
      consistency, transactions.
  R7. Multi-tenancy model (if any): how tenant is resolved, where isolation is enforced.
  R8. Scalability limits by design: in-memory state (sessions, rate limits, caches) that breaks with >1
      instance, single points of failure, long synchronous work in request path, file system writes on
      ephemeral hosts.
  R9. Give an ARCHITECTURE FITNESS verdict: what is good and should be kept, what will hurt in 6–12
      months, what should change before adding features.

S. CODE STRUCTURE & CONVENTIONS
  S1. Annotated folder tree (2–3 levels) explaining what lives where. Where would a new developer add
      a new page / API / DB table / background job?
  S2. Naming conventions, file organisation (by feature vs by type), consistency across modules.
  S3. TypeScript/typing strictness (`strict`, `any` count, `@ts-ignore`/`@ts-expect-error` count,
      `eslint-disable` count), Python typing / mypy, etc. Give the numbers.
  S4. Lint/format setup and whether it passes (Phase 0.8 results). Pre-commit hooks.
  S5. Shared components / design system: reused or copy-pasted? Duplicate implementations of same UI.

═══════════════════════════════════════════════════════════════════════════════
PHASE 2 — CODE QUALITY, DATA, PERFORMANCE, TESTING, OPERATIONS
═══════════════════════════════════════════════════════════════════════════════
Q. CODE QUALITY & MAINTAINABILITY
  Q1. Hotspots: largest files/functions, highest complexity, most-changed files (git log churn) —
      churn × complexity = top refactor candidates. List top 10 with numbers.
  Q2. Duplication (copy-paste blocks), dead code (unused exports, unreachable routes, unused deps —
      knip/ts-prune/depcheck/vulture), commented-out code, TODO/FIXME/HACK count with top examples.
  Q3. Error handling: swallowed errors (empty catch), inconsistent error shapes, missing error
      boundaries, unhandled promise rejections, retries without backoff.
  Q4. Readability: magic numbers, deep nesting, mixed responsibilities, inconsistent async patterns.
  Q5. Frontend specifics (if any): component size, prop drilling, effect misuse, client bundles pulling
      server code, hydration issues, accessibility basics (labels, alt, contrast, keyboard), i18n.

D. DATA & DATABASE (deep review — table by table)
  Sources of truth, in order: live schema (read-only introspection, if LIVE_CHECKS allows) → migrations →
  ORM schema/models (Prisma schema, Drizzle/TypeORM/Sequelize models, SQLAlchemy/Django models, Mongoose
  schemas) → generated types → raw SQL in code. Build the schema from ALL of them and report every
  place where they DISAGREE. Read-only introspection only: information_schema / pg_catalog queries,
  `\d+`, `SHOW CREATE TABLE`, `pg_indexes`, `pg_policies`, `pg_stat_user_tables` row estimates. Never
  query or print real row contents beyond counts/estimates.

  D1. Inventory: every table/collection/view/materialized view/enum/function/trigger/extension, with
      purpose (one line), approximate row count, owning feature/module, and whether code still uses it.
  D2. Per-table review — for EVERY table produce a row in a "table review" matrix:
      table | purpose | PK type | FKs | ownership/tenant column | timestamps | soft-delete | indexes |
      constraints | RLS | issues found | verdict (OK / needs fix / redesign).
  D3. Primary keys & identifiers: missing PKs, mixed PK types across tables (int vs uuid vs cuid vs
      text), sequential ids exposed publicly (enumeration), composite keys used inconsistently,
      natural keys (email, phone) used as PK.
  D4. Relationships: missing foreign keys (relation exists in code but not in DB), FK type mismatch
      (uuid vs text), wrong ON DELETE (cascade deleting money/audit data; orphans left by SET NULL/none),
      orphan rows likely (count via read-only query if allowed), polymorphic "type + id" columns with no
      integrity, many-to-many without a proper join table, 1-to-1 split tables that should be one.
  D5. Normalization & modelling: repeated data that should be its own table (address, status history,
      prices copied everywhere), over-normalisation causing many joins, comma-separated lists or arrays
      used as relations, JSON/JSONB columns used as a dumping ground for fields that are queried or
      filtered (should be columns), EAV patterns, wide "god tables" (> ~30 columns), derived/cached values
      stored without a recompute strategy.
  D6. CONFUSION & INCONSISTENCY (call each one out explicitly):
      - naming: mixed snake_case/camelCase/PascalCase, singular vs plural table names, same concept with
        different names (user_id vs userId vs owner vs created_by vs customer_id), ambiguous names
        (data, info, value, type, status2, temp, old_, new_, _copy, _backup, test tables).
      - duplicate/overlapping tables storing the same thing (users + profiles + accounts + customers with
        overlapping columns; two order tables), and which one is actually the source of truth.
      - columns with the same name but different meaning/type in different tables.
      - booleans that should be a status enum (is_active + is_deleted + is_blocked combos), status stored
        as free text with inconsistent values, magic numbers (status = 3).
      - dead/legacy columns and tables no code reads or writes; columns code references that do not exist.
      - schema vs ORM vs TypeScript type mismatches (nullable in DB but required in code, or vice versa).
      Produce a "confusion list" table: item | where | what is confusing | recommended canonical form.
  D7. Data types: money as float/real (should be integer minor units or numeric/decimal), timestamps
      without timezone, dates stored as text, phone/postal codes as integers, unbounded text where a
      length limit matters, wrong enum vs lookup-table choice, uuid stored as text, precision issues.
  D8. Constraints & integrity: NOT NULL missing on required fields, UNIQUE missing where duplicates break
      logic (email, slug, external ids, one-active-subscription-per-user via partial unique index),
      CHECK constraints missing (amount >= 0, valid ranges, status values), defaults missing or wrong,
      validation done only in the app layer.
  D9. Indexes: missing indexes on FKs and on columns used in WHERE/ORDER BY/JOIN in actual code queries
      (map each hot query to its index), duplicate/redundant indexes, unused indexes (pg_stat if
      allowed), missing composite or partial indexes, missing unique indexes, indexes on low-cardinality
      columns. Note N+1 queries and unbounded queries in code with file:line.
  D10. Multi-tenancy & ownership: every user/tenant-owned table has an owner/tenant column, it is
       NOT NULL, indexed, and enforced (RLS or query layer). Tables missing it.
  D11. Audit & lifecycle: created_at/updated_at present and auto-maintained (trigger/ORM), created_by/
       updated_by where needed, soft-delete consistency (deleted_at vs is_deleted, are soft-deleted rows
       filtered everywhere? do unique constraints account for them?), history/audit tables for money,
       permissions and medical/financial records.
  D12. Sensitive data at rest: PII/PHI/financial columns identified; encrypted/hashed where required
       (passwords, tokens, OTPs, API keys hashed; national IDs encrypted); secrets stored in plain columns.
  D13. Migrations: tool used, ordered and reproducible from zero (can a fresh DB be built?), squashed
       history, destructive migrations without backups, migrations edited after being applied, manual
       changes made in dashboard but missing from migrations (drift), down/rollback strategy, seeds
       containing real data or real credentials.
  D14. Queries & transactions: multi-step writes without transactions, missing row locks on
       check-then-act, long transactions, raw SQL locations, connection pooling config (esp. serverless).
  D15. Scale & growth: largest/fastest-growing tables, tables that will need partitioning/archiving,
       retention policy, unbounded log/event tables.
  D16. Backups / PITR / retention / restore tested? (from config/docs; note, don't test).
  D17. Give a DATABASE VERDICT: what is well designed, the top schema problems ranked, and a proposed
       target-schema change list (migrations to write) with risk level for each (safe / needs backfill /
       breaking). Do NOT write or run these migrations unless FIX_MODE allows AND I approve.

P. PERFORMANCE
  P1. Bundle/client: bundle size (build output), heavy deps shipped to client, images not optimised,
      fonts, third-party scripts.
  P2. Server: slow paths in request cycle, missing caching, sequential awaits that could be parallel,
      large JSON payloads, missing pagination, cold-start heavy imports.
  P3. DB: see D3; connection pooling config for serverless.
  P4. Give the top 5 performance wins ranked by impact/effort. (No load tests against live systems.)

X. TESTING & QA
  X1. Test types present (unit / integration / e2e / contract / visual), frameworks, where they live.
  X2. Results from Phase 0.8: how many tests, pass/fail, runtime. Coverage if measurable offline.
  X3. What critical flows have NO tests (auth, payments, permissions, data deletion).
  X4. Test quality: assertions meaningful? heavy mocking hiding bugs? flaky patterns? tests run in CI?

O. DEVOPS, CI/CD & OBSERVABILITY
  O1. Local setup: can a new dev run it from README alone? List actual steps needed, gaps found.
  O2. CI pipeline: steps (lint, type-check, test, build, audit, deploy), required checks, branch
      protection (if visible), secrets handling in CI, `pull_request_target` misuse, unpinned actions.
  O3. Environments: dev/staging/prod separation, preview deployments, how deploys happen, rollback.
  O4. Containers/IaC: Dockerfile best practice (multi-stage, non-root, .dockerignore, pinned base),
      compose, k8s/terraform — misconfig only from repo, don't touch infra.
  O5. Observability: structured logging, error tracking, metrics, tracing, health checks, alerting,
      audit logs for admin actions and money moves; PII/secrets in logs.

DOC. DOCUMENTATION & KNOWLEDGE
  DOC1. README accuracy, API docs (OpenAPI?), ADRs, runbooks, env var documentation (.env.example
        complete?). What a new developer would get stuck on.

═══════════════════════════════════════════════════════════════════════════════
PHASE 3 — SECURITY CHECKLIST (test every item)
═══════════════════════════════════════════════════════════════════════════════
A. SECRETS & ENVIRONMENT
  A1. Every env/config file present (.env*, *.env, config/*.json, docker-compose env, CI files): git-ignored?
      (`git check-ignore`)
  A2. Ever committed? `git log --all --full-history -- <file>` + history scan for secret patterns (API
      keys, private keys, JWT secrets, DB URLs with passwords, `sk_live`, `AKIA`, `-----BEGIN`, `xox`,
      service-role keys). Report commit hash + file, never the value.
  A3. Hard-coded secrets in source, tests, seeds, notebooks, mobile bundles, Dockerfiles, CI YAML.
  A4. Public-exposed vars (NEXT_PUBLIC_*, VITE_*, REACT_APP_*, EXPO_PUBLIC_*, PUBLIC_*) holding secrets;
      check built client bundle if a build exists.
  A5. Signing secrets (JWT, cookie, session, webhook, cron) ≥32 random bytes? Dev fallback secrets that
      could run in prod? App refuses to boot in prod if a required secret is missing?
  A6. .env.example / docs leaking real values; local .env pointing at PRODUCTION (operational risk).
  A7. Least privilege: god-mode keys (DB service role, cloud admin, payment secret) used where a scoped
      key would do; reachable from client code paths?
  A8. Anything exposed → "Rotate now" list.

B. AUTHENTICATION
  B1. Generic login errors (no user enumeration, no account-state leaks before password check).
  B2. Rate limits on login, signup, reset, OTP send/verify, refresh, MFA. Keyed on spoofable value
      (left-most X-Forwarded-For)? In-memory per instance? Bypass by calling the auth provider directly?
  B3. Password policy & hashing (algorithm, cost), breached-password check.
  B4. Reset tokens: entropy, expiry, single-use, user-bound, not leaked in URL/referrer/logs, host-header
      injection in reset links, sessions revoked after reset.
  B5. Email/OTP verification: entropy, expiry, atomic attempt limit, hashed at rest, constant-time compare,
      resend limits.
  B6. SMS/voice OTP: caller-chosen destination? country allowlist? per-number/user/global caps (SMS pumping)?
  B7. OAuth/SSO: state, PKCE, redirect_uri allowlist, account-linking takeover by email, unverified email.
  B8. MFA bypass paths, recovery codes.
  B9. Client-type headers/flags that unlock behaviour (client-controlled?).
  B10. Mock/dev login, impersonation, "sign in as", debug backdoors reachable in prod.

C. SESSIONS & TOKENS
  C1. Cookie flags: HttpOnly, Secure, SameSite, Path, Domain, lifetime.
  C2. Signed/encrypted cookies; tamper rejected?
  C3. JWT: alg pinned (no `none`, no HS/RS confusion), signature + exp/nbf/aud/iss verified, tokens in
      localStorage.
  C4. Logout / password change / role removal / block → sessions & tokens revoked?
  C5. Session fixation, concurrent sessions, refresh rotation & reuse detection.

AZ. AUTHORIZATION (most bugs live here — be exhaustive)
  AZ1. For EVERY entry point in Phase 0.5: auth check present, RIGHT check (role/permission/module), on the
       SERVER, before any side effect? Produce a route × guard matrix.
  AZ2. IDOR/BOLA on every id/code/slug param, incl. nested resources, bulk endpoints, exports, downloads.
  AZ3. Vertical escalation: user hitting admin endpoints; setting own role/plan/flags via profile update,
       signup payload or mass assignment.
  AZ4. Mass assignment: raw body written to models (role, isAdmin, balance, status, ownerId, verified, price).
  AZ5. Scoped staff (per tenant/shop/region) enforced on every action or only in UI?
  AZ6. Tenant id from session, never from request body.
  AZ7. Admin panel: layout guard AND page guard AND API guard. Unsafe defaults (null flag ⇒ admin)?
       Creating super-admins outside intended flow?
  AZ8. Exported server actions / RPC functions without guards (they are public endpoints).

E. DATABASE & BaaS
  E1. RLS / Firebase rules on every table; permissive policies (`using (true)`, `to anon`); can a user
      UPDATE own privileged columns (role, verified, blocked, balance, email)? triggers / column grants.
  E2. Storage buckets: public? anonymous LIST? public write/delete? sensitive files in public buckets?
      (verify with read-only list using the PUBLIC key if LIVE_CHECKS allows)
  E3. SECURITY DEFINER functions callable by anon/authenticated; search_path set?
  E4. SQL injection: string-built SQL, ORM raw/unsafe, filter strings from input
      (`.or(\`id.eq.${input}\`)`), LIKE wildcards, ORDER BY injection.
  E5. NoSQL operator injection; GraphQL depth/complexity limits, introspection in prod.
  E6. Security migrations actually applied (read-only check).

F. INPUT HANDLING & INJECTION
  F1. XSS: dangerouslySetInnerHTML, v-html, innerHTML, markdown/HTML render, SVG uploads, javascript:
      URLs in href/src, JSON-LD/inline script escaping, email templates, PDF generators. Stored XSS
      reaching ADMIN screens = critical.
  F2. Command injection, path traversal / zip slip, template injection, prototype pollution, unsafe
      deserialization, ReDoS.
  F3. SSRF on any server-side fetch of user URLs (image import, webhooks, previews, PDF, AI tools);
      internal IPs / 169.254.169.254 blocked?
  F4. Open redirect on next/redirect/returnTo — same-origin relative only?
  F5. Header/CRLF injection, host-header poisoning.
  F6. Schema validation on all bodies (types, lengths, enums, non-negative numbers, max array sizes),
      especially money/quantity fields.

G. FILE UPLOAD & MEDIA
  G1. Auth per upload type; owner-bound paths.
  G2. Magic-byte type check; SVG/HTML/JS blocked; size & count limits; image re-encoding.
  G3. Public vs private bucket, unguessable names, signed-URL expiry.
  G4. Storage abusable as free public hosting?

H. BUSINESS LOGIC & MONEY
  H1. Server-side price/amount calc; negative/zero/overflow; currency/rounding; double-spend.
  H2. Race conditions: check-then-act without CAS/row locks (accept twice, redeem twice, withdraw twice).
  H3. Workflow skipping (step 3 without step 2, approve own request).
  H4. Coupon/referral/trial abuse.
  H5. On-demand email/SMS/call/AI sends without cost limits.

PAY. PAYMENTS, IDEMPOTENCY & DUPLICATE PREVENTION (mandatory if ANY money moves)
  Applies to: payments, checkouts, subscriptions, invoices, wallets/credits, refunds, payouts,
  transfers, escrow, coupons/credits, order creation, and anything that triggers a charge or a paid
  provider call (SMS, AI). If none exist, write "N/A — no money flows found" with the evidence you searched.
  For EVERY money flow found, record a row in a "payment flow matrix" and give it one status:
    ✅ Implemented correctly · ⚠️ Implemented with issues · ❌ Not implemented · ❓ Needs verification

  PAY1. Flow inventory: list every money flow end to end (client action → API → provider call →
        webhook → DB write → fulfilment: account/plan/credits/order/email). Provider(s) used (Stripe,
        PayPal, Paddle, Razorpay, local gateways, crypto…), API version, SDK version. Mermaid sequence
        diagram for each main flow.
  PAY2. Outbound idempotency (app → provider): every create/charge/refund/payout/transfer call sends an
        idempotency key (e.g. Stripe `Idempotency-Key` / `idempotencyKey` option). Check the key is:
        - deterministic per BUSINESS operation (order id / checkout id / attempt id stored in DB), NOT
          random per request (a new uuid on every retry gives zero protection);
        - reused on retries of the same operation, different for genuinely new operations;
        - not reused across different amounts/params (provider will error or behave unexpectedly);
        - persisted before the call so a crash/timeout + retry uses the same key.
  PAY3. Inbound idempotency (client → app): can a double-click, browser back/refresh, network retry,
        mobile retry or two tabs create two orders/charges/sessions? Look for: client-generated
        Idempotency-Key header + server-side store with unique constraint, disabled submit button
        (UI-only = not enough), "one pending checkout per user/cart" rule, reuse of an existing open
        checkout session instead of creating a new one.
  PAY4. Webhook idempotency: provider event id (e.g. Stripe `event.id`) stored in a processed-events
        table with a UNIQUE constraint, checked atomically (insert-first or upsert, not select-then-insert);
        duplicate/redelivered events are acknowledged (2xx) without re-running side effects; out-of-order
        events handled (e.g. `payment_intent.succeeded` before `checkout.session.completed`, refund
        before success); state transitions guarded (only pending → paid, never paid → paid again).
  PAY5. Fulfilment idempotency: granting the product (plan, credits, account/challenge, order status,
        license, email/receipt) happens ONCE even if both the success redirect AND the webhook fire, or
        the webhook fires twice. Check: is fulfilment triggered from the client success page (unsafe —
        must be webhook/server-verified)? Is there a unique constraint on (provider_payment_id) /
        (order_id) in payments/fulfilment tables? Are emails/receipts deduplicated?
  PAY6. Database guarantees: UNIQUE constraints on provider ids (payment_intent id, charge id,
        checkout session id, refund id, payout id, event id); status column with allowed transitions;
        writes wrapped in a transaction; row lock or conditional update
        (`UPDATE ... SET status='paid' WHERE id=$1 AND status='pending'` + check affected rows) instead of
        read-then-write; ledger/balance changes append-only with a unique reference.
  PAY7. Race conditions: two concurrent webhook deliveries, webhook + success-page race, two concurrent
        checkout requests, concurrent refund requests, concurrent wallet debits, coupon redeemed twice.
        Identify each check-then-act and whether it is atomic. Serverless/multi-instance: in-memory
        locks or caches used as dedupe = ❌.
  PAY8. Amount & price integrity: amount and currency computed SERVER-SIDE from trusted prices (price ids
        / DB), never taken from the client; metadata (user id, plan, order id) set server-side and verified
        on webhook; amount paid on webhook compared with expected amount before fulfilment; currency and
        minor units correct; discounts/coupons validated server-side.
  PAY9. Webhook security: signature verified with the raw body and endpoint secret; timestamp tolerance
        / replay protection; test-mode events rejected in production (`livemode` check); endpoint not
        bypassable via another route; secret per environment.
  PAY10. Failure & retry handling: provider timeout → is the result reconciled (retrieve by idempotency
         key / payment id) instead of blindly retrying with a new key? Async payment methods (3DS, bank
         debits, delayed capture) handled? Failed/abandoned checkouts expire/cleaned up?
  PAY11. Refunds, disputes & payouts: refund once only (unique refund reference, status guard),
         partial refunds summed correctly, chargeback/dispute webhooks revoke access, payouts/withdrawals
         idempotent and double-approval-proof.
  PAY12. Subscriptions (if any): duplicate subscriptions per customer prevented, upgrade/downgrade
         proration from provider, cancellation/expiry webhooks revoke access, renewal fulfilment
         idempotent.
  PAY13. Reconciliation & audit: is there a job or report that compares provider records with DB
         (missed or duplicate webhooks)? Payment audit log (who/what/when, amounts) present? Logs free of
         card data and secrets? Card data never touches the server (tokenised / hosted checkout →
         PCI scope).
  PAY14. Tests: are duplicate delivery, double-submit, out-of-order and concurrent scenarios tested?
         If not, write the exact STAGING test plan (e.g. Stripe CLI `stripe trigger` / resend the same
         event twice, double-click checkout, send two parallel requests with the same key) — never run
         these against production or with live keys.

  Payment flow matrix (required in the report):
    flow | provider call | outbound idem key | inbound dedupe | webhook dedupe | fulfilment once |
    DB unique constraints | race-safe | amount server-side | status (✅/⚠️/❌/❓) | finding IDs
  Severity guidance: possible double charge, double fulfilment, free product via duplicate/forged
  event, or wrong amount = 🔴 Critical/High. Finding IDs: PAY-001…

I. API & TRANSPORT
  I1. CORS (no `*` with credentials, no reflected Origin).
  I2. CSRF on cookie-auth state changes; state-changing GETs.
  I3. Security headers: HSTS, CSP (enforced?), nosniff, frame-ancestors, Referrer-Policy,
      Permissions-Policy. (read-only HEAD/GET if LIVE_CHECKS allows)
  I4. Error leaks: stack traces, DB errors, internal paths, versions; count routes returning raw
      `error.message`.
  I5. Debug/health/metrics/admin endpoints public; source maps in prod; `.git`/`.env` served.
  I6. Unbounded list endpoints.
  I7. Old API versions/aliases with weaker checks.

J. WEBHOOKS, CRON & INTERNAL SERVICES
  J1. Webhook signature verification + replay protection.
  J2. Cron/internal endpoints: secret in header, constant-time compare, not guessable.
  J3. Sidecars/workers/websockets authenticated? internet-reachable? can attackers inject events or burn
      paid upstream sessions (AI, telephony)?
  J4. Service-to-service tokens scoped and rotated.

K. AI / LLM FEATURES (if present)
  K1. Prompt injection from user content into tool-using agents → writes, money moves, exfiltration?
  K2. Tool permissions follow the CALLER's permissions?
  K3. Sensitive data sent to model provider; model output rendered as HTML?
  K4. Per-user cost limits; model/provider keys server-side only.

L. DEPENDENCIES & SUPPLY CHAIN
  L1. Package-manager audit (npm/pnpm/yarn audit, pip-audit, bundle audit, cargo audit) — high/critical
      with affected path.
  L2. Framework/auth/parser versions with known CVEs.
  L3. Lockfile committed; postinstall scripts; typosquat-looking packages; unpinned CDN scripts (SRI?).
  L4. License risks (GPL/AGPL in a closed SaaS, unknown licenses) — list only.

M. INFRASTRUCTURE (from repo config only)
  M1. Container runs as root; secrets baked into layers; .dockerignore covers .env/.git.
  M2. Exposed ports, debug mode, NODE_ENV/DEBUG in prod, exposed DB/queue admin panels.
  M3. Reverse proxy real-IP header trusted correctly.
  M4. TLS everywhere, HTTP→HTTPS.

N. PRIVACY & DATA EXPOSURE
  N1. Over-returning API fields (hashes, tokens, other users' PII, internal notes); `select("*")` to client.
  N2. PII in URLs, analytics, error trackers, third-party scripts.
  N3. Public pages / sitemaps / search exposing private records.
  N4. Account deletion really deletes/anonymises; exports protected; data retention.

MB. MOBILE / PUBLIC CLIENT (if any)
  MB1. Secrets in app bundle; deep-link hijack; API trusting client claims (role, price, user id);
       insecure local storage of tokens; certificate pinning (note).

CMP. COMPLIANCE (per COMPLIANCE setting; if auto, infer from domain and say why)
  CMP1. Map relevant controls to evidence: e.g. HIPAA (PHI access logging, encryption at rest/in transit,
        BAA-covered vendors, minimum necessary), PCI-DSS (card data never touches servers / tokenised,
        SAQ scope), GDPR (lawful basis, consent, DSAR export/delete, data residency, processors).
  CMP2. List gaps as findings. This is an engineering gap analysis, not legal advice — say so.

═══════════════════════════════════════════════════════════════════════════════
PHASE 4 — SEVERITY, SCORING & PRIORITISATION
═══════════════════════════════════════════════════════════════════════════════
Severity for every finding (security AND non-security):
  🔴 Critical — remote/unauthenticated compromise, mass data leak, money theft, data loss, prod outage
  🔴 High     — auth bypass, privilege escalation, sensitive data exposure, cost abuse at scale,
               architecture flaw that blocks scaling or causes data corruption
  🟠 Medium   — needs an account/conditions; partial data; significant maintainability/perf cost
  🟢 Low      — hardening, cleanup, consistency
  ℹ️ Info     — design notes, observations
Confidence: "Confirmed live (read-only)" | "Confirmed in code" | "Possible — needs verification".
Effort: S (<2h) | M (≤1 day) | L (≤1 week) | XL (>1 week).
Finding IDs: SEC-001, PAY-001, ARCH-001, QUAL-001, DATA-001, PERF-001, TEST-001, OPS-001, DEP-001, DOC-001, CMP-001.

Health scorecard (1–5, with one-line justification each): Security, Architecture, Code quality,
Type safety, Database design (schema & integrity), Payments & idempotency (or N/A), Performance, Testing, CI/CD & Ops, Observability, Documentation,
Dependency health, Compliance readiness. Plus an overall verdict:
"Safe to build on" / "Build on after fixing X" / "Needs significant rework first".

═══════════════════════════════════════════════════════════════════════════════
PHASE 5 — OUTPUT FILES (write all to OUTPUT_DIR, prose in REPORT_LANGUAGE)
═══════════════════════════════════════════════════════════════════════════════
Every file starts with: title, date, commit hash, scope, and a 3–5 line "Khulasa / TL;DR".
Use tables for inventories, Mermaid for diagrams, fenced code (≤10 lines) for evidence.
Cross-link files with relative links. No secret values anywhere.

  00-README.md                  Index of all files + executive summary: what the project is (5 lines),
                                overall verdict, health scorecard table, severity counts, top 10 findings
                                (one line each, linked), "do these first" list.
  01-project-overview.md        Product purpose, users & roles, main journeys, domain, regulated data,
                                repo facts (age, size, LOC by language, contributors, activity).
  02-tech-stack.md              Full stack table: layer | technology | version | latest | status
                                (OK/outdated/EOL) | where configured. Duplicated/abandoned tools.
  03-architecture.md            Style, Mermaid diagrams (context, containers, key sequence, ER),
                                layering, boundaries, data flow, trust boundaries, scalability limits,
                                fitness verdict (keep / change / risk).
  04-code-structure.md          Annotated folder tree, conventions, "where to add X" guide,
                                typing/lint stats, shared components.
  05-code-quality.md            Hotspot table (file | LOC | complexity | churn), duplication, dead code,
                                TODO/FIXME summary, error-handling patterns, frontend notes. QUAL findings.
  06-data-and-database.md       Full database review: inventory (D1), Mermaid ER diagram of ALL main
                                tables with keys and relations, per-table review matrix (D2), the
                                "confusion list" (D6), sections for keys, relations, normalization, types,
                                constraints, indexes (hot query → index map), tenancy, audit/soft-delete,
                                sensitive columns, migrations & drift, transactions, growth, backups,
                                database verdict + proposed migration list with risk levels.
                                DATA findings use IDs DATA-001… and also appear in 15-tech-debt-register.md.
  07-api-and-integrations.md    Attack-surface / endpoint inventory table (method | path | auth guard |
                                role | validated? | notes), third-party integrations table (service |
                                purpose | keys used | server/client | webhook verified?).
  08-security-audit.md          Security summary table (# | Title | Severity | Confidence | Area | Status),
                                then every SEC finding with: Where, What, How an attacker uses it
                                (non-destructive proof, placeholders only), Impact, Evidence, Fix + how to
                                verify, Confidence. Then route × guard matrix, "Checked and OK ✅",
                                "Not applicable / not tested".
  08b-payments-and-idempotency.md
                                Section PAY in full: flow inventory with Mermaid sequence diagrams,
                                the payment flow matrix with ✅/⚠️/❌/❓ per flow, a clear answer to
                                "Is idempotency implemented? Yes / Partly / No — and where it breaks",
                                every PAY finding (Where, What, How duplication happens, Impact, Evidence,
                                Fix with code/migration sketch, how to verify), and the staging test plan.
                                If no money flows exist, the file states that with the evidence searched.
  09-secrets-and-env.md         Table: secret NAME | where defined | client-exposed? | in git history? |
                                strength | action (OK / rotate / move server-side). NEVER values.
                                .env.example completeness check.
  10-performance.md             Findings + top 5 wins (impact/effort).
  11-testing.md                 Test inventory, run results, coverage, untested critical flows, plan.
  12-devops-ci-observability.md Local setup reality check, CI pipeline, environments, Docker/IaC,
                                logging/monitoring/alerting gaps.
  13-dependencies.md            Audit results (high/critical), outdated majors, licenses, supply-chain notes.
  14-compliance-privacy.md      Applicable regimes and why, control → evidence → gap table, privacy findings.
  15-tech-debt-register.md      Every non-security debt item: ID | area | description | impact | effort |
                                suggested fix. Sorted by impact/effort.
  16-action-plan.md             Ordered plan: "Rotate now / Today", "This week", "Next 2–4 weeks",
                                "Backlog". Each item links to finding IDs, has owner placeholder and
                                effort. Deploy checklist (migrations, env vars, dashboard settings).
                                Suggested refactors BEFORE adding new features.
  17-onboarding-guide.md        For the next developer: how to run locally (verified steps), key
                                concepts, glossary of domain terms, where things live, gotchas found
                                during this audit, open questions for the previous team/client.
  18-client-production-readiness-report.md
                                CLIENT-FACING report, written LAST, after all other files are done.
                                Rules for this file are in PHASE 6 below.
  findings.csv                  One row per finding: id,title,severity,confidence,area,effort,file,status
                                (for importing into Jira/Linear/Sheets).
  AUDIT_PROGRESS.md             The working checklist, all items ticked or marked N/A / not tested.

If SCOPE is not `full`, still create 00-README.md and 16-action-plan.md, plus only the relevant files,
and list skipped files with reason in 00-README.md.

═══════════════════════════════════════════════════════════════════════════════
PHASE 6 — CLIENT REPORT: 18-client-production-readiness-report.md
═══════════════════════════════════════════════════════════════════════════════
Write this ONLY after every other file is complete, by summarising them. It is shared with the client,
so it must be safe to send outside the team and understandable by a non-technical reader.
Language: CLIENT_REPORT_LANGUAGE. Tone: professional, factual, calm, no blame on previous developers.

SAFETY RULES FOR THIS FILE (stricter than the internal reports):
- NO secret values, NO masked secret shapes, NO key names that reveal a provider account.
- NO exploit steps, request payloads, attacker walkthroughs, or exact vulnerable file:line. Describe
  the risk and the fix in plain words ("some admin pages can be opened without a login check").
- NO internal people names, no contributor stats, no code excerpts.
- Every item must map to an internal finding ID (shown in a small "Ref" column) so the team can trace it.

STRUCTURE (exactly, with these icons):

  # Production Readiness Report — <Project name>
  Prepared for: CLIENT_NAME · Prepared by: PREPARED_BY · Date · Version reviewed (commit short hash)

  ## 1. Executive summary
  - 4–6 plain-language lines: what was reviewed, overall condition, can it go live now.
  - Go-live status, one of:
      🛑 NOT READY for production — blockers must be fixed first
      ⚠️ READY WITH CONDITIONS — can launch after the "Must fix" items
      ✅ READY for production — only improvements remain
  - Counts by priority (table with icons).

  ## 2. Priority legend
  | Icon | Priority | Meaning | When |
  | 🔴 | P0 — Blocker | Must be fixed before going live; real risk of data leak, money loss, or outage | Before launch |
  | 🟠 | P1 — High | Should be fixed before launch; serious risk or major quality issue | Before launch / launch week |
  | 🟡 | P2 — Medium | Fix soon after launch | First 30 days |
  | 🟢 | P3 — Low | Improvement / hardening | Backlog |
  | ℹ️ | Note | Information or recommendation | — |

  ## 3. Health overview
  Table: Area | Status icon (✅ Good / ⚠️ Needs work / ❌ Critical) | One-line summary.
  Areas: 🔐 Security · 💳 Payments & duplicate-charge protection · 🗄️ Database · 🏗️ Architecture · 🧹 Code quality · ⚡ Performance ·
  🧪 Testing · 🚀 Deployment & infrastructure · 📈 Monitoring & logging · 📦 Third-party libraries ·
  ⚖️ Privacy & compliance · 📚 Documentation.

  ## 4. 🛑 Must be done BEFORE production
  All P0 then P1 items, most important first. For each item:
    ### 🔴 P0-01 · <Short plain title>            (icon by priority, numbered P0-01, P1-01…)
    - **Area:** <icon + area>
    - **What we found:** 1–2 plain sentences.
    - **Why it matters (business impact):** data / money / users / reputation / legal.
    - **What we will do:** the fix in plain words.
    - **Effort:** S / M / L / XL (with rough hours or days)
    - **Needs from client:** (only if any — e.g. access, decision, budget, vendor account) or "Nothing"
    - **Ref:** internal finding IDs
  Group by area under small headings if there are more than 10 items.

  ## 5. 📅 Recommended within 30 days after launch
  P2 items as a table: # | Icon | Area | Item | Impact | Effort | Ref.

  ## 6. 🧭 Longer-term improvements
  P3 items + architecture/database improvements as a short table.

  ## 7. ✅ What is already in good shape
  Bullet list of strengths found (gives the client a balanced picture).

  ## 8. 📋 Pre-launch checklist
  A checkbox list the client and team can tick together, covering at least:
    - [ ] All 🔴 P0 items fixed and re-verified
    - [ ] All 🟠 P1 items fixed or formally accepted by the client (with reason)
    - [ ] Exposed/old keys rotated
    - [ ] Production environment variables set; no test/dev keys in production
    - [ ] Database migrations applied and backups/restore verified
    - [ ] Security headers, HTTPS and domain/SSL configured
    - [ ] Error tracking, logging and uptime monitoring active
    - [ ] Critical flows tested on staging (login, payments, permissions, data deletion)
    - [ ] Payments: no double charge / double fulfilment (idempotency keys, webhook dedupe,
          unique constraints) verified on staging with duplicate and parallel requests
    - [ ] Payment webhooks verified, live keys only in production, test events rejected
    - [ ] Rate limits / cost limits on SMS, email and AI features
    - [ ] Privacy policy / terms / compliance items in place (if applicable)
    - [ ] Rollback plan ready
  Add project-specific items found during the audit.

  ## 9. 🤝 Decisions and inputs needed from the client
  Numbered list: question / decision, why it is needed, options, deadline suggestion.

  ## 10. 🗓️ Suggested timeline
  Short phased plan (e.g. Week 1: P0 · Week 2: P1 + re-test · Launch · First 30 days: P2) with total
  estimated effort range. Estimates are ranges, clearly marked as estimates.

  ## 11. Scope & limitations
  What was reviewed, what was not (e.g. live penetration testing, load testing, infrastructure outside
  the repository), and that compliance notes are an engineering review, not legal advice.

Priority mapping from internal severity (adjust with judgement, note any change):
  🔴 Critical → P0 · 🔴 High → P0 if exploitable/data-loss before launch, else P1 · 🟠 Medium → P1 if it
  affects money, auth, personal data or launch stability, else P2 · 🟢 Low → P3 · ℹ️ Info → Note.

Before finishing, re-read this file once as if you were the client: remove jargon, check that no
secret, exploit detail or file path leaked, and that every item has a priority icon and a Ref.

═══════════════════════════════════════════════════════════════════════════════
FINAL CHAT REPLY
═══════════════════════════════════════════════════════════════════════════════
After writing the files, reply in chat (in REPORT_LANGUAGE) with:
  1. OUTPUT_DIR path and file list.
  2. Overall verdict + health scorecard (one line per area).
  3. Severity counts.
  4. Top 5 findings, one line each.
  5. Anything that needs MY action now: keys to rotate, migrations to apply, staging tests to run,
     questions for the client / previous team.
  6. What you could NOT check and why.
  7. Payments: one line — idempotency Implemented / Partly / Not implemented / N/A, plus the worst
     PAY finding if any.
  8. Client report: go-live status (🛑 / ⚠️ / ✅), count of P0/P1/P2/P3 items, and the path of
     18-client-production-readiness-report.md, with a reminder that I should review it before sending.
If FIX_MODE is not report-only: exactly what you changed (files), how you verified it (type-check,
build, tests), and update each finding's Status in the report and findings.csv.
````

---

## Kaise istemal karein

1. Naye project ki root par Claude Code (ya koi aur AI coding agent) kholein.
2. Prompt ke upar `SETTINGS` set karein:
   - `REPORT_LANGUAGE`: report ki zubaan (default Roman Urdu; code/paths English hi rahenge).
   - `OUTPUT_DIR`: jahan saari `.md` files banengi (default `docs/audit/<date>/`).
   - `FIX_MODE`: `report-only` rakhein to sirf report banegi. `fix-critical` / `fix-all` par fix bhi karega, lekin migration, dependency upgrade aur key rotation se pehle poochega.
   - `SCOPE`: pehli dafa `full` rakhein. Sirf jaldi overview chahiye to `quick`.
   - `LIVE_CHECKS`: production ko bilkul touch nahi karwana to `off`.
   - `COMPLIANCE`: healthcare ke liye `HIPAA`, payments ke liye `PCI-DSS`, EU users ke liye `GDPR`; pata nahi to `auto`.
3. Poora block paste karein aur chalne dein.

## Bara project ho to

- Agent ko pehle kahein: "Sirf Phase 0 karo aur `AUDIT_PROGRESS.md` bana do." Inventory dekh kar phir Phase 1, 2, 3 ek ek kar ke chalayein.
- Session beech mein toot jaye to naya session khol kar kahein: "`docs/audit/<date>/AUDIT_PROGRESS.md` parho aur wahin se continue karo."
- Security audit (Phase 3) ko alag session mein chalana behtar hai, taake context poora security par focus rahe.
- Database bara ho (bohat saari tables) to section D ko bhi alag session mein chalayein: "Sirf section D karo aur `06-data-and-database.md` likho."

## Output kya milega

`00-README.md` se shuru karein: is mein verdict, scorecard, top findings aur baqi files ke links hain. `16-action-plan.md` batata hai pehle kya karna hai, `17-onboarding-guide.md` team ke naye developers ke liye hai, aur `findings.csv` ko Jira/Linear/Sheets mein import kar sakte hain.

`08b-payments-and-idempotency.md` payment wale projects ke liye hai. Is mein har payment flow ke saamne likha hoga ke idempotency ✅ sahi implemented hai, ⚠️ hai magar issue ke saath, ❌ hai hi nahi, ya ❓ staging par check karni hai. Double charge, double fulfilment aur race conditions bhi check hongi.

`18-client-production-readiness-report.md` client ke saath share karne ke liye hai. Is mein yeh hoga:
- go-live status: 🛑 Not ready / ⚠️ Ready with conditions / ✅ Ready.
- har kaam ki priority icon ke saath: 🔴 P0 Blocker, 🟠 P1 High, 🟡 P2 Medium, 🟢 P3 Low.
- "production se pehle kya hona chahiye" ki list aur pre-launch checklist.
- client se kaun se decisions chahiye, aur timeline.

Is file mein secrets, exploit steps aur file paths nahi hote. Phir bhi client ko bhejne se pehle khud ek dafa parh lein. `SETTINGS` mein `CLIENT_NAME`, `PREPARED_BY` aur `CLIENT_REPORT_LANGUAGE` bhar dein.

**Note:** Prompt production par sirf read-only checks allow karta hai. Brute force, load test, signup, SMS ya koi bhi likhne wala test staging par khud chalayein. "Needs verification" wale findings ke saath likha hoga ke staging par kya test karna hai. Compliance section engineering gap analysis hai, legal advice nahi.
