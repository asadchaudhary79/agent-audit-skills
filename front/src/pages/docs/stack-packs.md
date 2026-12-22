---
layout: ../../layouts/DocsLayout.astro
title: Stack packs
description: Extra checks for specific frameworks and services, loaded only when recon detects that stack.
editPath: src/pages/docs/stack-packs.md
---

Generic checklists are blind to framework-specific traps. Packs add depth where it matters, and only for the stacks your project uses, so the agent's context stays small.

| Pack | Loads when the project uses | Examples of what it checks |
|---|---|---|
| Next.js | `nextjs` | Known RSC and middleware advisories (by lockfile version), middleware matchers that miss routes |
| Supabase | `supabase` | Service-role key exposure, RLS on every table, `using (true)` policies, update policies |
| Stripe | `stripe` | Live keys in clients, server-side prices, idempotency keys, webhook signatures and dedupe |
| Prisma | `prisma` | `$queryRawUnsafe`, mass assignment, IDOR via `findUnique`, `Float` for money, `db push` in production |
| Django | `django` | `DEBUG`, `ALLOWED_HOSTS`, secure cookies, unscoped querysets, DRF `fields = '__all__'`, `@csrf_exempt` without a signature check, `mark_safe` on user data |
| FastAPI / Flask | `fastapi`, `flask` | Routers without auth dependencies, `dict` bodies and `setattr` mass assignment, `text(f"...")` SQL, unverified JWTs, `FileResponse` traversal, SSRF, CORS with credentials, blocking calls in `async def` |
| Expo / React Native | `expo`, `react-native` | Secrets in the bundle, token storage, deep links, OTA update signing, WebViews |
| Express / NestJS | `express`, `nestjs` | Middleware order, IDOR, JWT algorithms, body limits, stack traces in errors |
| MongoDB | `mongodb` | Operator injection, IDOR, over-fetching, unbounded arrays, multi-document transactions |

## How a pack is used

1. `recon.py` writes the detected stacks to `recon.json`.
2. The skill loads the matching pack files alongside its main checklist.
3. Findings from packs use the normal IDs and format.

<div class="callout note"><b>Advisories change</b><p>Packs name example CVEs. Confirm current fixed versions from the vendor advisory, or let the dependency scanners check with your permission.</p></div>

Want a pack for your stack? See [Contributing](/docs/contributing/#write-a-stack-pack).
