# Security Checklist

Test **every** item. Record a finding, `checked — OK` (one line), or `N/A — <reason>`.
Phase 0 (attack surface inventory) must be complete before section AZ. Sections G, K, MB, E and J
follow the "load only what applies" table in `core-rules.md`; also load the matching stack packs.

## Phase 0 — Attack surface inventory

- Every entry point: HTTP routes/API handlers (method + path + auth guard + role), server actions/RPC,
  GraphQL resolvers, webhooks, cron/scheduled jobs, queue consumers, websocket servers, upload
  endpoints, admin routes, CLI scripts, edge/middleware, mobile deep links.
- Roles: anonymous, user, vendor/partner, staff, admin, super-admin, service — and what each may do.
- Trust boundaries: browser ↔ server, mobile ↔ API, server ↔ DB (RLS?), server ↔ third parties,
  service ↔ service, sidecars. Where sensitive data enters, is stored, and leaves.

## A. Secrets & environment

- **A1** Every env/config file present (`.env*`, `*.env`, `config/*.json`, docker-compose env, CI
  files). Git-ignored? (`git check-ignore -v <file>`)
- **A2** Ever committed? `git log --all --full-history -- <file>` plus a history scan for secret
  patterns (API keys, private keys, JWT secrets, DB URLs with passwords, `sk_live`, `AKIA`,
  `-----BEGIN`, `xox`, service-role keys). Report commit hash + file, **never the value**.
- **A3** Hard-coded secrets in source, tests, seeds, notebooks, mobile bundles, Dockerfiles, CI YAML.
- **A4** Client-exposed env vars (`NEXT_PUBLIC_*`, `VITE_*`, `REACT_APP_*`, `EXPO_PUBLIC_*`,
  `PUBLIC_*`) holding secrets. Check the built client bundle if one exists.
- **A5** Signing secrets (JWT, cookie, session, webhook, cron) ≥ 32 random bytes? Dev fallback secrets
  that could run in production? Does the app refuse to boot in production if a required secret is
  missing?
- **A6** `.env.example`/docs leaking real values; local `.env` pointing at production (operational risk).
- **A7** Least privilege: god-mode keys (DB service role, cloud admin, payment secret) used where a
  scoped key would do; reachable from client code paths?
- **A8** Anything exposed → "Rotate now" list.

## B. Authentication

- **B1** Generic login errors (no user enumeration, no account-state leaks before password check).
- **B2** Rate limits on login, signup, reset, OTP send/verify, refresh, MFA. Keyed on a spoofable value
  (left-most `X-Forwarded-For`, client headers)? In-memory per instance (resets, multiple instances)?
  Can the auth provider be called directly (public anon key) to bypass the app limiter?
- **B3** Password policy and hashing (algorithm, cost); breached-password check.
- **B4** Reset tokens: entropy, expiry, single use, user-bound, not leaked in URL/referrer/logs,
  host-header injection in reset links, sessions revoked after reset.
- **B5** Email/OTP verification: entropy, expiry, atomic attempt limit, hashed at rest, constant-time
  compare, resend limits.
- **B6** SMS/voice OTP: caller-chosen destination? Country allowlist? Per-number/user/global daily caps
  (SMS pumping / toll fraud)?
- **B7** OAuth/SSO: `state`, PKCE, `redirect_uri` allowlist, account-linking takeover by email,
  unverified-email login.
- **B8** MFA bypass paths; recovery codes.
- **B9** Client-type headers/flags that unlock behaviour (client-controlled?).
- **B10** Mock/dev login, impersonation, "sign in as", debug backdoors reachable in production.

## C. Sessions & tokens

- **C1** Cookie flags: `HttpOnly`, `Secure`, `SameSite`, `Path`, `Domain`, lifetime.
- **C2** Signed/encrypted cookie values; tampering rejected?
- **C3** JWT: algorithm pinned (no `none`, no HS/RS confusion), signature + `exp`/`nbf`/`aud`/`iss`
  verified, secret strength, tokens in `localStorage` (XSS exposure).
- **C4** Logout / password change / role removal / block → sessions and tokens revoked?
- **C5** Session fixation, concurrent sessions, refresh-token rotation and reuse detection.

## AZ. Authorization (most bugs live here — be exhaustive)

- **AZ1** For **every** entry point: auth check present, the **right** check (role/permission/module),
  on the **server**, before any side effect. Produce a **route × guard matrix**.
- **AZ2** IDOR/BOLA on every id/code/slug parameter, including nested resources, bulk endpoints,
  exports, file downloads, invoices.
- **AZ3** Vertical escalation: normal user reaching admin/staff endpoints; setting own role/plan/flags
  via profile update, signup payload or mass assignment.
- **AZ4** Mass assignment: raw body written to models (`role`, `isAdmin`, `balance`, `status`,
  `ownerId`, `verified`, `price`).
- **AZ5** Scoped staff (per tenant/shop/region) enforced on every action or only in the UI?
- **AZ6** Tenant id taken from the session, never from the request body.
- **AZ7** Admin panel: layout guard AND page guard AND API guard (defence in depth). Unsafe defaults
  (null flag ⇒ admin)? Creating super-admins outside the intended flow?
- **AZ8** Exported server actions / RPC functions without guards (they are public endpoints).

## E. Database & backend-as-a-service

- **E1** RLS / Firebase rules on every table; permissive policies (`using (true)`, `to public`/`anon`);
  can a user UPDATE their own privileged columns (role, verified, blocked, balance, email)? Triggers,
  column grants.
- **E2** Storage buckets: public? anonymous LIST? public write/delete? sensitive files (IDs, invoices,
  chats) in public buckets? Verify with a read-only list using the **public** key if `LIVE_CHECKS`
  allows.
- **E3** `SECURITY DEFINER` functions callable by anon/authenticated; `search_path` set?
- **E4** SQL injection: string-built SQL, ORM `raw`/`unsafe`, filter strings from input
  (`.or(\`id.eq.${input}\`)`), LIKE wildcards from input, ORDER BY injection.
- **E5** NoSQL operator injection; GraphQL depth/complexity limits; introspection enabled in production.
- **E6** Security migrations actually applied (read-only check).

## F. Input handling & injection

- **F1** XSS: `dangerouslySetInnerHTML`, `v-html`, `innerHTML`, markdown/HTML rendering, SVG uploads,
  `javascript:` URLs in `href`/`src`, JSON-LD/inline script escaping, email templates, PDF generators.
  Stored XSS that reaches **admin** screens is critical.
- **F2** Command injection, path traversal / zip slip, template injection, prototype pollution, unsafe
  deserialization, ReDoS.
- **F3** SSRF on any server-side fetch of a user-supplied URL (image import, webhooks, link previews,
  PDF render, AI tools). Internal IPs and `169.254.169.254` blocked?
- **F4** Open redirect on `next`/`redirect`/`returnTo` — same-origin relative paths only?
- **F5** Header/CRLF injection; host-header poisoning (reset links, canonical URLs).
- **F6** Schema validation on all request bodies (types, lengths, enums, non-negative numbers, max array
  sizes), especially money/quantity fields.

## G. File upload & media

- **G1** Auth per upload type; owner-bound paths (can user A write into user B's folder?).
- **G2** Magic-byte type check (not just MIME/extension); SVG/HTML/JS blocked; size and count limits;
  image re-encoding.
- **G3** Public vs private bucket; unguessable names; signed-URL expiry.
- **G4** Can anonymous/low-privilege users use storage as free public hosting?

## H. Business logic & money (see the payments checklist for full depth)

- **H1** Server-side price/amount calculation; negative/zero/overflow; currency/rounding; double spend.
- **H2** Race conditions: check-then-act without compare-and-swap or row locks (accept twice, redeem
  twice, withdraw twice, stock decrement twice).
- **H3** Workflow skipping (step 3 without step 2, approve own request, mark own job paid).
- **H4** Coupon/referral/promo/trial abuse.
- **H5** On-demand email/SMS/call/AI requests without cost limits.

## X. Exceptional conditions (OWASP A10:2025)

- **X1** Fail-open on error: auth/permission/payment checks inside `try` blocks whose `catch` lets the
  request continue, returns 200, or defaults to "allowed".
- **X2** Swallowed errors: empty `catch`, `catch { return null }`, `.catch(() => {})`, Python
  `except: pass` — especially in webhooks, payments, auth and data writes.
- **X3** Partial failure: multi-step writes that are not rolled back when a later step fails
  (charge succeeded but order not saved, credits granted twice after a retry).
- **X4** Error responses: stack traces, SQL errors, internal paths or provider error bodies returned
  to clients; different errors that reveal whether a record exists.
- **X5** Resource exhaustion on error paths: unbounded retries, retry without backoff, missing
  timeouts on outbound calls, unhandled promise rejections that crash the process.
- **X6** Webhook/queue semantics: handlers that return 2xx after failing (event lost) or 5xx after
  succeeding (duplicate processing).

## I. API & transport

- **I1** CORS: no `*` with credentials; no reflected `Origin`.
- **I2** CSRF on cookie-auth state changes (SameSite, origin check, token); state-changing GETs.
- **I3** Security headers: HSTS, CSP (enforced or report-only?), `X-Content-Type-Options`,
  `frame-ancestors`/`X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`.
- **I4** Error leaks: stack traces, SQL/DB errors, internal paths, versions. Count routes returning raw
  `error.message`.
- **I5** Debug/health/metrics/admin endpoints public; source maps in production; directory listing;
  `.git` or `.env` served.
- **I6** Unbounded list endpoints (scraping, DoS).
- **I7** Old API versions/aliases with weaker checks.

## J. Webhooks, cron & internal services

- **J1** Incoming webhooks: signature verified with the provider secret over the raw body; replay
  protection (timestamp/nonce).
- **J2** Cron/internal endpoints: secret required, in a header (not URL), constant-time compare, not
  guessable.
- **J3** Sidecars/workers/websocket servers: authenticated? internet-reachable? can attackers inject
  events or consume paid upstream sessions (AI, telephony)?
- **J4** Service-to-service tokens scoped and rotated.

## K. AI / LLM features (if present)

- **K1** Prompt injection from user content (messages, reviews, documents) into agents with tools —
  can injected text trigger writes, money moves, data exfiltration?
- **K2** Tool permissions follow the **caller's** permissions (not god mode)?
- **K3** Sensitive data sent to the model provider; model output rendered as HTML (XSS)?
- **K4** Per-user cost limits on AI endpoints; provider keys server-side only.

## L. Dependencies & supply chain (summary; see dependencies checklist)

- **L1** Package-manager audit — high/critical with affected path.
- **L2** Framework/auth/parser versions with known CVEs.
- **L3** Lockfile committed; postinstall scripts; typosquat-looking packages; unpinned CDN scripts (SRI).
- **L4** CI: secrets in logs; `pull_request_target` misuse; unpinned third-party actions.

## M. Infrastructure (from repo config only — never attack infra)

- **M1** Container runs as root; secrets baked into image layers; `.dockerignore` covers `.env`/`.git`.
- **M2** Exposed ports, debug mode, `NODE_ENV`/`DEBUG` in production, exposed DB/queue admin panels.
- **M3** Reverse proxy: which header carries the real client IP; trusted correctly?
- **M4** TLS everywhere; HTTP → HTTPS.
- **M5** Audit logging of auth failures, admin actions and money moves; PII/secrets in logs.

## N. Privacy & data exposure

- **N1** API responses over-returning fields (hashes, tokens, other users' phone/email, internal notes,
  admin-only fields); `select("*")` passed straight to clients.
- **N2** PII in URLs, analytics, error trackers, third-party scripts.
- **N3** Public pages / sitemaps / search indexes exposing private records.
- **N4** Account deletion really deletes/anonymises; exports protected; retention.

## MB. Mobile / public client (if any)

- **MB1** Secrets in the app bundle; deep-link hijack; API trusting client claims (role, price, user id);
  tokens in insecure local storage; certificate pinning (note).

## Output requirements

- Summary table: `# | ID | Title | Severity | Confidence | Area | Status`.
- Every finding in the template from `findings-format.md`.
- Route × guard matrix: `method | path | guard used | role required | ownership check | validated? | notes`.
- Secrets table: `secret NAME | where defined | client-exposed? | in git history? | strength | action
  (OK / rotate / move server-side)` — **never values**.
- "Checked and OK ✅" list and "Not applicable / not tested" list.
