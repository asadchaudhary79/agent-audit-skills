# Next.js pack

## Versions and advisories (check first)
- **React Server Components RCE — CVE-2025-55182 (Dec 2025, CVSS 10.0).** App Router apps on Next.js
  15.x/16.x and React 19.0.0–19.2.0 RSC packages. Fixed in Next.js 15.0.5, 15.1.9, 15.2.6, 15.3.6,
  15.4.8, 15.5.7, 16.0.7 (React 19.0.1/19.1.2/19.2.1); later follow-up RSC advisories raised the React
  floor again — check the current React and Next.js advisories. Unpatched = Critical.
- **Middleware authorization bypass — CVE-2025-29927.** Fixed in 12.3.5, 13.5.9, 14.2.25, 15.2.3.
  If auth lives only in middleware on an older version = Critical.
- Read the exact versions from the lockfile, not `package.json` ranges.

## Authorization
- **Middleware is not enough.** Check the `matcher` really covers every protected path (API routes,
  `/_next/data`, server actions posting to pages). Every route handler and server action must check
  the session itself (defence in depth).
- **Server Actions are public POST endpoints.** Every exported function in a `'use server'` file, or
  inline `async function` with `'use server'`, needs: session check, authorization/ownership check,
  input validation (zod), before any side effect. Hidden UI is not protection.
- **Route handlers** (`app/**/route.ts`): check each exported method (GET/POST/PUT/PATCH/DELETE)
  separately; a guarded GET does not protect PATCH in the same file.
- `params`/`searchParams` ids used in queries without an ownership filter = IDOR.

## Data exposure
- Server Components passing whole DB rows to Client Components serialize every field to the browser
  (password hashes, internal notes, other users' emails). Select only needed fields.
- Secrets imported into a module that a client component also imports. Use `import 'server-only'` in
  modules that hold secrets or DB clients.
- `NEXT_PUBLIC_*` env vars are public. Any key with SECRET/SERVICE_ROLE/PRIVATE in it = Critical.
- Authenticated data in cached routes: `fetch` cache / static rendering / `unstable_cache` or
  `'use cache'` keyed without the user → one user's data served to another. Check `dynamic`,
  `revalidate`, `cache: 'no-store'` on personalised pages.

## Config (`next.config.*`)
- `images.remotePatterns` with `hostname: '**'` or broad wildcards turns `/_next/image` into an open
  image proxy (cost abuse, SSRF-like fetching). `dangerouslyAllowSVG: true` without CSP = XSS risk.
- `productionBrowserSourceMaps: true` exposes source.
- Security headers (`headers()`): CSP, HSTS, `X-Content-Type-Options`, `frame-ancestors`,
  `Referrer-Policy`. Missing = Low/Medium depending on XSS surface.
- `rewrites`/`redirects` that forward to internal hosts or take user input.

## Other
- `redirect()` / `NextResponse.redirect()` with user-controlled `next`/`callbackUrl` = open redirect.
- Auth.js/NextAuth: `AUTH_SECRET` set and strong; `callbacks.signIn`/`jwt` do not trust profile email
  for linking unverified accounts; `trustHost` only behind a trusted proxy.
- `revalidatePath`/`revalidateTag` callable from unauthenticated actions/routes = cache abuse.
- Draft/preview mode routes protected by a secret compared in constant time, not in the URL logs.
