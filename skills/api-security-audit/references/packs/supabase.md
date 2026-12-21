# Supabase pack

## Keys
- `service_role` key (or `SUPABASE_SERVICE_ROLE_KEY`) must never reach the browser, a mobile bundle,
  or a `NEXT_PUBLIC_`/`EXPO_PUBLIC_` variable. It bypasses RLS completely = Critical.
- The anon/publishable key is public by design; security then rests entirely on RLS and policies.
- Server code using the service-role client for user requests: every query must add the user filter
  itself (it is effectively god mode). Prefer a per-request client with the user's JWT.

## Row Level Security (from migrations in `supabase/migrations`)
- RLS enabled on **every** table in exposed schemas (`public` and any schema in the API settings).
  A table without RLS is readable/writable by anyone with the anon key.
- Policies with `using (true)` / `with check (true)` for `insert`, `update`, `delete` or `all` = anyone
  can modify. `using (true)` for `select` is fine only for truly public data (catalogues).
- `update` policies need **both** `using` and `with check`; otherwise users can move rows to other
  owners. Users must not be able to update privileged columns (`role`, `is_admin`, `credits`,
  `balance`, `verified`, `user_id`): use column grants, a trigger, or a separate admin-only table.
- Policies that reference `auth.jwt() -> 'user_metadata'` trust data the user can edit; use
  `app_metadata` or a roles table instead.
- Policies that query other tables with RLS can recurse or leak; look for `security definer`
  helper functions with `set search_path = ''`.
- Views run with the owner's rights unless created with `security_invoker = true` → may bypass RLS.

## Functions and RPC
- `security definer` functions in exposed schemas are callable by `anon`/`authenticated` unless
  `revoke execute ... from public, anon, authenticated` → check grants. Each must set `search_path`.
- RPCs that take a `user_id` argument instead of using `auth.uid()` = IDOR.

## Storage
- Public buckets: anyone can read objects; `storage.objects` policies decide listing/upload/delete.
- Upload policies must bind the path to the user (`(storage.foldername(name))[1] = auth.uid()::text`).
- Sensitive files (IDs, invoices, medical documents) in public buckets = High/Critical.

## Auth settings (from `supabase/config.toml` or docs; note what you cannot see)
- Email confirmation on, OTP expiry short, rate limits on OTP/SMS, leaked-password protection,
  redirect URL allowlist without wildcards on foreign domains.

## Edge Functions
- `verify_jwt = false` functions must authenticate callers themselves (webhooks: verify signature).
- Secrets read from `Deno.env`, never committed in `supabase/functions/*/.env`.
