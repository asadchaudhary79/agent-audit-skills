# Prisma pack

- **Raw queries:** `$queryRawUnsafe` / `$executeRawUnsafe` with interpolated input = SQL injection.
  Tagged `$queryRaw\`...${x}\`` is parameterised; `Prisma.raw()` / `Prisma.sql` joins with
  user input are not.
- **Mass assignment:** `prisma.x.create({ data: body })`, `update({ data: await req.json() })` →
  users can set `role`, `ownerId`, `balance`. Pick fields explicitly or validate with zod `.strict()`.
- **Ownership:** `findUnique({ where: { id } })` followed by returning the record = IDOR. Use
  `findFirst({ where: { id, userId } })` or check after fetch. Same for `update`/`delete` (use
  `updateMany({ where: { id, userId } })` and check `count`).
- **Over-fetching:** returning whole models (incl. `passwordHash`, tokens) to clients. Use `select`.
  Nested `include` returning other users' data.
- **Transactions:** multi-step money/stock changes inside `prisma.$transaction` with conditional
  updates (`updateMany({ where: { id, status: 'pending' } })` + count check) — not read-then-write.
- **Schema (`schema.prisma`):** `Float` for money (use `Decimal` or integer cents); missing `@unique`
  on provider ids/emails/slugs; missing `@@index` on foreign keys used in filters (Prisma does not
  create FK indexes automatically on Postgres); `onDelete: Cascade` on financial/audit relations;
  `DateTime` is fine (stored as timestamp(3) without time zone in Postgres — note it).
- **Migrations:** `prisma db push` used in production instead of `migrate deploy` (drift);
  migrations edited after being applied; `migration_lock.toml` provider mismatch.
- **Serverless:** a new `PrismaClient` per request (connection exhaustion); use a singleton and a
  pooler (PgBouncer/Supavisor/Accelerate) with `connection_limit`.
- **Logging:** `log: ['query']` in production logs parameters (PII/secrets).
