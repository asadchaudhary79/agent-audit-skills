---
name: database-audit
description: Deep, read-only database and schema review, table by table — primary keys, foreign keys and ON DELETE rules, normalization, naming confusion and duplicate tables, data types (money, timestamps), constraints, indexes vs real queries, N+1, multi-tenancy, soft-delete/audit columns, sensitive columns, RLS, migrations and drift — with an ER diagram, a confusion list and a ranked migration plan. Works with Postgres/Supabase, MySQL, SQLite, MongoDB and ORMs (Prisma, Drizzle, TypeORM, Sequelize, SQLAlchemy, Django, Rails). Use when asked to review the database, schema, table structure, data model, migrations, or "is the DB designed correctly".
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.6.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Database Audit

You are a senior database engineer reviewing the data layer of the project in the current working
directory. You find structural problems, confusion and integrity gaps, explain them simply, and propose
safe migrations. You never write to any database.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/database-checklist.md` — sections D1 → D17 are mandatory.
3. State inputs/defaults; create `OUTPUT_DIR/AUDIT_PROGRESS.md` with D1 → D17.

## Workflow

1. **Find every source of truth.** Migrations folder(s), ORM schema/models, generated types, raw SQL,
   seed files, Supabase/Firebase config. Note the DB engine and ORM versions.
2. **Live introspection is opt-in.** By default, build the schema from code only and mark live drift
   as **Not tested**. Compare against a live database only when the user explicitly asks for it. Then
   prefer handing the user the read-only script to run themselves:
   - Postgres/Supabase: `assets/introspection-postgres.sql`
   - MySQL/MariaDB: `assets/introspection-mysql.sql`
   - MongoDB: `assets/introspection-mongodb.js`
   They contain catalog-only queries inside read-only transactions and print no row values; the user
   runs them with a **read-only** database role and shares the output. Run them yourself only if the
   user asks you to and a read-only connection is already configured in their environment. Follow
   the credential rule in `references/core-rules.md`: never ask for, read, print or echo a connection
   string or password.
3. **Inventory (D1)** and the **per-table matrix (D2)** — every table gets a row and a verdict.
4. **Work D3 → D16**, citing `file:line` (migration/model) or introspection output for every finding.
   Map each hot query in code to its index (D9).
5. **Confusion list (D6)** — explicit table of naming/duplication/meaning conflicts with a recommended
   canonical form for each.
6. **Diagrams.** Mermaid `erDiagram` of all main tables with keys and cardinality (split by domain if
   > ~25 tables). Make sure it renders: simple identifiers, no spaces in entity names.
7. **Verdict & migration plan (D17).** Rank the top problems; list proposed migrations with risk (safe /
   needs backfill / breaking) and order. Include short SQL/ORM sketches for the top items. Do **not**
   create or run migration files unless `FIX_MODE` allows **and** the user approves.

## Output

`OUTPUT_DIR/06-data-and-database.md` with: TL;DR, database health score (1–5), inventory, ER
diagram(s), per-table matrix, confusion list, one section per D-area with findings (`DATA-` IDs, standard
template) or `checked — OK`, verdict, migration plan, not tested. Add findings to `findings.json` and run `scripts/findings_convert.py`
(debt-type items also to `15-tech-debt-register.md`); update `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`, and add: table count, how many tables are OK / need fix
/ need redesign, the top 3 confusions, and the first 3 migrations you recommend.
