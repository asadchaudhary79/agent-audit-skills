-- Read-only schema introspection for MySQL / MariaDB / PlanetScale.
-- Never print row contents. Set the session read-only first:
--   mysql --database=<db> -e "SET SESSION TRANSACTION READ ONLY; SOURCE introspection-mysql.sql;"

SET SESSION TRANSACTION READ ONLY;
SET SESSION MAX_EXECUTION_TIME = 15000;

-- 1. Tables with estimated rows, engine, size
SELECT table_name, engine, table_rows AS est_rows,
       ROUND((data_length + index_length) / 1024 / 1024, 1) AS size_mb, table_collation
FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE'
ORDER BY data_length + index_length DESC;

-- 2. Columns
SELECT table_name, column_name, column_type, is_nullable, column_default, column_key, extra
FROM information_schema.columns
WHERE table_schema = DATABASE()
ORDER BY table_name, ordinal_position;

-- 3. Tables without a primary key
SELECT t.table_name AS table_without_pk
FROM information_schema.tables t
LEFT JOIN information_schema.table_constraints c
  ON c.table_schema = t.table_schema AND c.table_name = t.table_name AND c.constraint_type = 'PRIMARY KEY'
WHERE t.table_schema = DATABASE() AND t.table_type = 'BASE TABLE' AND c.constraint_name IS NULL;

-- 4. Foreign keys with ON DELETE / ON UPDATE rules
SELECT k.table_name, k.column_name, k.referenced_table_name, k.referenced_column_name,
       r.delete_rule, r.update_rule, k.constraint_name
FROM information_schema.key_column_usage k
JOIN information_schema.referential_constraints r
  ON r.constraint_schema = k.constraint_schema AND r.constraint_name = k.constraint_name
WHERE k.table_schema = DATABASE() AND k.referenced_table_name IS NOT NULL;

-- 5. Indexes
SELECT table_name, index_name, non_unique, seq_in_index, column_name, cardinality
FROM information_schema.statistics
WHERE table_schema = DATABASE()
ORDER BY table_name, index_name, seq_in_index;

-- 6. Unique and check constraints
SELECT table_name, constraint_name, constraint_type
FROM information_schema.table_constraints
WHERE table_schema = DATABASE() AND constraint_type IN ('UNIQUE','CHECK');

-- 7. Suspicious types: float money, varchar dates, JSON columns
SELECT table_name, column_name, column_type
FROM information_schema.columns
WHERE table_schema = DATABASE()
  AND ( (data_type IN ('float','double') AND column_name REGEXP 'amount|price|balance|total|cost|fee|tax|credit|wallet')
     OR (data_type IN ('varchar','char','text') AND column_name REGEXP '(_at|_date|date_|_on)$')
     OR data_type = 'json' );

-- 8. Unused indexes (requires performance_schema / sys schema; skip if unavailable)
-- SELECT * FROM sys.schema_unused_indexes WHERE object_schema = DATABASE();

-- 9. Triggers and routines
SELECT trigger_name, event_object_table, action_timing, event_manipulation
FROM information_schema.triggers WHERE trigger_schema = DATABASE();
SELECT routine_name, routine_type, security_type
FROM information_schema.routines WHERE routine_schema = DATABASE();
