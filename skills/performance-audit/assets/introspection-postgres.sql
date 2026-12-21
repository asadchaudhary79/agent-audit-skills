-- Read-only schema introspection for PostgreSQL (incl. Supabase, Neon, RDS).
-- Run ONLY catalog queries. Never print row contents. Wrap in a read-only transaction:
--   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f introspection-postgres.sql
-- Change the schema list below if the app uses schemas other than 'public'.

BEGIN READ ONLY;
SET LOCAL statement_timeout = '15s';

-- 1. Tables with estimated row counts and size
SELECT n.nspname AS schema, c.relname AS table, c.reltuples::bigint AS est_rows,
       pg_size_pretty(pg_total_relation_size(c.oid)) AS total_size,
       c.relrowsecurity AS rls_enabled, c.relforcerowsecurity AS rls_forced
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind IN ('r','p') AND n.nspname IN ('public')
ORDER BY pg_total_relation_size(c.oid) DESC;

-- 2. Columns (type, nullability, default)
SELECT table_schema, table_name, column_name, data_type, udt_name, is_nullable, column_default,
       character_maximum_length, numeric_precision, numeric_scale
FROM information_schema.columns
WHERE table_schema IN ('public')
ORDER BY table_name, ordinal_position;

-- 3. Tables without a primary key
SELECT c.relname AS table_without_pk
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind = 'r' AND n.nspname IN ('public')
  AND NOT EXISTS (SELECT 1 FROM pg_constraint p WHERE p.conrelid = c.oid AND p.contype = 'p');

-- 4. All constraints (PK, FK, UNIQUE, CHECK) with definitions and ON DELETE behaviour
SELECT conrelid::regclass AS table, conname, contype, pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE connamespace = ANY (SELECT oid FROM pg_namespace WHERE nspname IN ('public'))
ORDER BY conrelid::regclass::text, contype;

-- 5. Foreign keys without a supporting index (first FK column must lead an index)
SELECT c.conrelid::regclass AS table, c.conname AS fk,
       pg_get_constraintdef(c.oid) AS definition
FROM pg_constraint c
WHERE c.contype = 'f'
  AND c.connamespace = ANY (SELECT oid FROM pg_namespace WHERE nspname IN ('public'))
  AND NOT EXISTS (
    SELECT 1 FROM pg_index i
    WHERE i.indrelid = c.conrelid AND i.indkey[0] = c.conkey[1]
  );

-- 6. Indexes with definitions and usage (usage stats since last reset)
SELECT s.relname AS table, s.indexrelname AS index, s.idx_scan AS scans,
       pg_size_pretty(pg_relation_size(s.indexrelid)) AS size, pg_get_indexdef(s.indexrelid) AS definition
FROM pg_stat_user_indexes s
WHERE s.schemaname IN ('public')
ORDER BY s.idx_scan ASC, pg_relation_size(s.indexrelid) DESC;

-- 7. Duplicate indexes (same table, same columns)
SELECT indrelid::regclass AS table, array_agg(indexrelid::regclass) AS duplicate_indexes
FROM pg_index
GROUP BY indrelid, indkey, indclass, indexprs::text, indpred::text
HAVING count(*) > 1;

-- 8. Suspicious types: money-like columns as float, timestamps without time zone, json dumping grounds
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema IN ('public')
  AND ( (data_type IN ('real','double precision')
         AND column_name ~* '(amount|price|balance|total|cost|fee|tax|credit|wallet)')
     OR data_type = 'timestamp without time zone'
     OR data_type IN ('json','jsonb') );

-- 9. RLS policies (Supabase / Postgres)
SELECT schemaname, tablename, policyname, permissive, roles, cmd, qual, with_check
FROM pg_policies WHERE schemaname IN ('public', 'storage')
ORDER BY tablename, policyname;

-- 10. Tables with RLS disabled
SELECT c.relname AS table_rls_disabled
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind = 'r' AND n.nspname = 'public' AND NOT c.relrowsecurity;

-- 11. SECURITY DEFINER functions and their search_path / grants
SELECT p.proname AS function, pg_get_function_identity_arguments(p.oid) AS args,
       p.prosecdef AS security_definer, p.proconfig AS config,
       has_function_privilege('public', p.oid, 'EXECUTE') AS public_can_execute,
       CASE WHEN EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'anon')
            THEN has_function_privilege('anon', p.oid, 'EXECUTE') END AS anon_can_execute,
       CASE WHEN EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'authenticated')
            THEN has_function_privilege('authenticated', p.oid, 'EXECUTE') END AS authenticated_can_execute
FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
WHERE n.nspname = 'public' AND p.prosecdef;
-- anon/authenticated columns are NULL when those roles do not exist (non-Supabase databases).

-- 12. Triggers
SELECT event_object_table AS table, trigger_name, action_timing, event_manipulation, action_statement
FROM information_schema.triggers WHERE trigger_schema IN ('public')
ORDER BY event_object_table;

-- 13. Enums and their values
SELECT t.typname AS enum, string_agg(e.enumlabel, ', ' ORDER BY e.enumsortorder) AS values
FROM pg_type t JOIN pg_enum e ON e.enumtypid = t.oid GROUP BY t.typname;

-- 14. Extensions
SELECT extname, extversion FROM pg_extension ORDER BY extname;

-- 15. Column grants (privileged columns updatable by app roles?)
SELECT grantee, table_name, column_name, privilege_type
FROM information_schema.column_privileges
WHERE table_schema = 'public' AND privilege_type IN ('UPDATE','INSERT')
  AND grantee NOT IN ('postgres','supabase_admin','service_role')
ORDER BY table_name, column_name;

ROLLBACK;
