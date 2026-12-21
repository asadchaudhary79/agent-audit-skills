# API Security Checklist (OWASP API Security Top 10:2023 + GraphQL, gRPC and spec drift)

Use with `security-checklist.md` (AZ, F, I sections) for depth. Finding prefix: `API-`.
Every item: finding, `checked — OK` (one line of what you verified) or `N/A — <reason>`.

## API0. Inventory (do this first, it drives everything else)

- [ ] Every API surface: REST routes, server actions, RPC endpoints (`supabase.rpc`, tRPC), GraphQL
      schema and resolvers, gRPC services, websockets, webhooks, public/partner APIs, mobile-only APIs.
- [ ] For each operation: `method | path or operation | auth (none / session / API key / JWT / mTLS) |
      object ids taken | role required | validated? | rate limited? | paginated?`.
- [ ] Specs: OpenAPI/Swagger, `.graphql` schema, `.proto` files (`recon.json` → `api_spec_files`).
      Compare the spec with the code: routes in code but not in the spec (**shadow APIs**), routes in the
      spec with no handler, old versions (`/v1/` next to `/v2/`) still deployed (**zombie APIs**).

## API1. Broken Object Level Authorization (BOLA)

- [ ] Every operation that takes an object id (path, query, body, GraphQL argument, nested id) checks
      that the caller owns or may access **that** object, in the query itself (`WHERE id = $1 AND
      owner_id = $2`) or via RLS, not by trusting a hidden field.
- [ ] Bulk endpoints (`ids[]`), exports, file downloads and "related object" includes are checked
      per object, not only for the first one.
- [ ] Ids are not the only control (UUIDs are not authorization).

## API2. Broken Authentication

- [ ] Every non-public operation requires authentication; list the public ones and why.
- [ ] Token validation: signature, algorithm allow-list, `exp`, `aud`, `iss`; no unsigned/`none` JWTs.
- [ ] API keys: hashed at rest, scoped, revocable, never accepted in query strings, not shared between
      environments. Machine-to-machine credentials are not user credentials.
- [ ] Credential endpoints (login, token, reset, OTP) have rate limits and lockout.

## API3. Broken Object Property Level Authorization (BOPLA)

- [ ] **Excessive data exposure:** responses return only fields the caller may see (no `SELECT *`,
      no password hashes, internal notes, other users' emails, tokens). Serializers/DTOs, not raw rows.
- [ ] **Mass assignment:** writes accept an allow-list of fields; `role`, `is_admin`, `credits`,
      `balance`, `owner_id`, `tenant_id`, `status`, `price` cannot be set by the client.
- [ ] GraphQL: field-level authorization on sensitive fields, not only on the root query.

## API4. Unrestricted Resource Consumption

- [ ] Pagination with a server-enforced maximum page size on every list endpoint.
- [ ] Limits on request body size, upload size, array lengths, string lengths and query complexity.
- [ ] Rate limits per user / key / IP on expensive operations (search, export, AI calls, email/SMS
      sends, image processing). Timeouts on outbound calls.
- [ ] GraphQL: depth limit, complexity/cost limit, batching/alias limits, persisted queries for
      public clients.

## API5. Broken Function Level Authorization (BFLA)

- [ ] Admin and internal operations check the **role** on the server (not just a hidden button).
- [ ] HTTP method confusion: a `GET` route that is guarded does not have an unguarded `PUT`/`DELETE`
      sibling; `OPTIONS`/`HEAD` don't bypass guards.
- [ ] Route × role matrix for every privileged operation.

## API6. Unrestricted Access to Sensitive Business Flows

- [ ] Flows that can be automated to hurt the business (sign-up bonuses, coupons, checkout, referral,
      ticket/stock reservation, OTP/SMS send, free trials) have anti-automation: rate limit, quota,
      CAPTCHA/attestation, idempotency, per-account caps.

## API7. Server-Side Request Forgery (SSRF)

- [ ] Any operation that fetches a URL given by the client (webhooks config, image/URL import,
      PDF render, link preview, OAuth/OIDC discovery) validates scheme/host against an allow-list,
      blocks private/link-local/metadata ranges after DNS resolution, and disables redirects.

## API8. Security Misconfiguration

- [ ] CORS: explicit origin allow-list; never reflect `Origin` with credentials.
- [ ] Error responses: no stack traces, SQL, internal hostnames; consistent 401/403/404.
- [ ] Transport: HTTPS only, HSTS; security headers on API responses where relevant.
- [ ] GraphQL introspection and playground disabled in production for non-public APIs.
- [ ] Debug, test or seed routes are not reachable in production.

## API9. Improper Inventory Management

- [ ] Every deployed version and host is known (staging, preview, legacy). Preview deployments do not
      use production data or secrets.
- [ ] Deprecated versions have a sunset plan; docs match reality.

## API10. Unsafe Consumption of APIs

- [ ] Data from third-party APIs is validated and treated as untrusted (schema check, size limits,
      no blind redirects, TLS verification on).
- [ ] Webhooks **received** from third parties verify signatures and timestamps (see `security-checklist.md` J).
- [ ] Timeouts, retries with backoff and circuit breaking on outbound calls.

## Input validation (applies to every operation)

- [ ] A schema validator (zod, joi, pydantic, class-validator, DRF serializers…) runs on body, query
      and params before use; types, ranges, enums and lengths are enforced.
- [ ] Injection: parameterized queries, no string-built SQL/NoSQL filters, no `$where`, no shell
      interpolation (see `security-checklist.md` F).

## Output requirements

`20-api-security.md` with the operation inventory table, the API1–API10 results (finding / OK / N/A),
shadow and zombie APIs, a "Top fixes" list, and every `API-` finding in the standard template. Map
each finding to `owasp_api_2023` in its `description` (e.g. "OWASP API1:2023 BOLA") and to OWASP Top
10:2025 + CWE in `standards`.
