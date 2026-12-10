# Database Checklist (table by table)

## Sources of truth

Build the schema from **all** of these and report every place where they **disagree**:

1. Live schema — read-only introspection only, if `LIVE_CHECKS` allows (see `assets/` SQL files).
2. Migrations (Prisma/Drizzle/Knex/TypeORM/Sequelize/Alembic/Django/Rails/Flyway/Liquibase/Supabase…).
3. ORM schema/models (Prisma schema, Drizzle tables, TypeORM entities, SQLAlchemy/Django models,
   Mongoose schemas, Firestore rules/types).
4. Generated types (e.g. `database.types.ts`).
5. Raw SQL in code.

Live introspection rules: run inside a read-only transaction (`BEGIN READ ONLY;` in Postgres,
`SET SESSION TRANSACTION READ ONLY;` in MySQL), use catalog/`information_schema` queries and row
**estimates** only. Never print real row contents. Never run migrations, seeds or `ANALYZE`.

## D1. Inventory

Every table, collection, view, materialized view, enum, function, trigger and extension, with: purpose
(one line), approximate row count, owning feature/module, and whether code still uses it.

## D2. Per-table review matrix (required)

One row per table:

`table | purpose | PK type | FKs | owner/tenant column | timestamps | soft-delete | indexes | constraints | RLS | issues | verdict (OK / needs fix / redesign)`

## D3. Primary keys & identifiers

Missing PKs; mixed PK types across tables (int vs uuid vs cuid vs text); sequential ids exposed publicly
(enumeration); composite keys used inconsistently; natural keys (email, phone) as PK.

## D4. Relationships

- Missing foreign keys (relation exists in code but not in DB).
- FK type mismatch (uuid vs text, int vs bigint).
- Wrong `ON DELETE`: cascade deleting money/audit/medical data; orphans left by `SET NULL`/no action.
- Likely orphan rows (count via read-only query if allowed).
- Polymorphic `type + id` columns with no integrity.
- Many-to-many without a proper join table; 1-to-1 split tables that should be one.

## D5. Normalization & modelling

- Repeated data that should be its own table (address, status history, prices copied everywhere).
- Over-normalisation causing many joins on hot paths.
- Comma-separated lists or arrays used as relations.
- JSON/JSONB used as a dumping ground for fields that are queried, filtered or validated.
- EAV patterns; wide "god tables" (> ~30 columns).
- Derived/cached values stored without a recompute strategy.

## D6. Confusion & inconsistency (call each one out explicitly)

- **Naming:** mixed `snake_case`/`camelCase`/`PascalCase`; singular vs plural tables; the same concept
  under different names (`user_id` vs `userId` vs `owner` vs `created_by` vs `customer_id`); ambiguous
  names (`data`, `info`, `value`, `type`, `status2`, `temp`, `old_`, `new_`, `_copy`, `_backup`, test
  tables).
- **Duplicate/overlapping tables** storing the same thing (`users` + `profiles` + `accounts` +
  `customers`; two order tables) — and which one is the source of truth.
- Columns with the same name but different meaning/type in different tables.
- Booleans that should be a status enum (`is_active` + `is_deleted` + `is_blocked` combos); status as
  free text with inconsistent values; magic numbers (`status = 3`).
- Dead/legacy columns and tables no code reads or writes; columns code references that do not exist.
- Schema vs ORM vs TypeScript mismatches (nullable in DB but required in code, or vice versa).

Produce a **confusion list** table: `item | where | what is confusing | recommended canonical form`.

## D7. Data types

Money as float/real (use integer minor units or `numeric`/`decimal`); timestamps without time zone;
dates as text; phone/postal codes as integers; unbounded text where a limit matters; enum vs lookup
table; uuid stored as text; precision issues.

## D8. Constraints & integrity

`NOT NULL` missing on required fields; `UNIQUE` missing where duplicates break logic (email, slug,
external ids, provider payment ids, one-active-subscription-per-user via partial unique index); `CHECK`
missing (amount ≥ 0, ranges, status values); missing or wrong defaults; validation only in app code.

## D9. Indexes

- Map each hot query in code (file:line) to the index that serves it; list queries with no index.
- Missing indexes on FKs and on WHERE/ORDER BY/JOIN columns.
- Duplicate/redundant indexes; unused indexes (`pg_stat_user_indexes` if allowed).
- Missing composite, partial or unique indexes; indexes on low-cardinality columns.
- N+1 queries and unbounded queries in code (file:line).

## D10. Multi-tenancy & ownership

Every user/tenant-owned table has an owner/tenant column that is `NOT NULL`, indexed and enforced
(RLS or query layer). List tables missing it.

## D11. Audit & lifecycle

`created_at`/`updated_at` present and auto-maintained; `created_by`/`updated_by` where needed;
soft-delete consistency (`deleted_at` vs `is_deleted`; filtered everywhere?; unique constraints aware
of soft-deleted rows?); history/audit tables for money, permissions, medical/financial records.

## D12. Sensitive data at rest

Identify PII/PHI/financial columns. Passwords, tokens, OTPs and API keys hashed; national IDs and
similar encrypted; secrets in plain columns flagged.

## D13. Migrations

Tool used; reproducible from zero (can a fresh DB be built?); squashed history; destructive migrations
without backups; migrations edited after being applied; manual dashboard changes missing from
migrations (drift); rollback strategy; seeds with real data or real credentials.

## D14. Queries & transactions

Multi-step writes without transactions; missing row locks on check-then-act; long transactions; raw SQL
locations; connection pooling config (especially serverless: pgbouncer/Supavisor/Prisma Accelerate).

## D15. Scale & growth

Largest and fastest-growing tables; candidates for partitioning/archiving; retention policy; unbounded
log/event tables.

## D16. Backups

Backups, PITR, retention, restore tested? (from config/docs; note only, never test.)

## D17. Database verdict

- What is well designed (keep).
- Top schema problems, ranked.
- **Proposed migration list**: `# | change | why | risk (safe / needs backfill / breaking) | order`.
  Do **not** write or run these migrations unless `FIX_MODE` allows **and** the user approves.

## Required diagrams

Mermaid `erDiagram` of all main tables with PK/FK and cardinality. If more than ~25 tables, split by
domain (auth, billing, core…) and draw one diagram per domain.
