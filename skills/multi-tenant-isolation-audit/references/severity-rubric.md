# Severity Rubric, Standards Mapping and the False-Positive Gate

Use this file to make severity **consistent across runs and agents**, to map findings to standards,
and to remove false positives before they reach a report.

## 1. Decide severity with these questions (in order)

1. **Who can trigger it?** Anyone on the internet → start at High. Needs an account → start at
   Medium. Needs admin, physical access, or an already-compromised machine → start at Low.
2. **What does it give them?** Other users' data, money, account takeover, code execution, or
   production down → raise one level (max Critical). Only information that helps another attack →
   lower one level.
3. **How much and how easily?** All users / one request / scriptable → keep or raise. One record,
   race window, unusual config → lower one level.
4. **Is it already exploitable today?** If a real control blocks it (verified in the refuter gate),
   lower to Low/Info or drop it.

## 2. Calibration examples

| Severity | Typical examples |
|---|---|
| 🔴 **Critical** | Service-role/admin key exposed to the browser; unauthenticated admin API; unverified payment webhook that grants products; client-controlled payment amount; SQL injection on a public endpoint; RLS `using (true)` on a table with personal data; `pull_request_target` checking out fork code with secrets; secrets committed to a public repo |
| 🔴 **High** | IDOR on another user's orders/files; mass assignment of `role`; stored XSS visible to other users; no webhook event dedupe (double credits); random idempotency keys on charges; weak/default JWT secret; no rate limit on OTP/SMS send (cost abuse); missing UNIQUE on provider payment id |
| 🟠 **Medium** | User enumeration on login; open redirect; cron secret in URL; timing-unsafe compare; float money columns; read-then-write status updates; swallowed errors in money paths; permissive CORS without credentials; missing CSP |
| 🟢 **Low** | Missing security headers with low impact; FK without index; timestamps without time zone; unpinned CI actions; source maps in production; verbose errors without secrets |
| ℹ️ **Info** | Naming confusion, duplicate libraries, documentation gaps, design notes |

Severity is about **impact × exploitability now**, not about how bad the code looks.

## 3. CVSS 4.0 (security findings, optional but preferred for High/Critical)

Give `standards.cvss_4_vector` and `standards.cvss_4_score` when you can justify each metric.
Common vectors:

| Pattern | Vector | Base score |
|---|---|---|
| IDOR read of other users' data (needs login) | `CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N` | 7.1 |
| Unauthenticated admin data API | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N` | 8.7 |
| Forged webhook grants paid product | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:N/SA:N` | 8.7 |
| Stored XSS seen by other users | `CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:P/VC:N/VI:N/VA:N/SC:L/SI:L/SA:N` | 5.1 |
| Open redirect | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:A/VC:N/VI:N/VA:N/SC:L/SI:L/SA:N` | 5.1 |

Scores above were computed with the CVSS 4.0 specification calculator. If you cannot compute a score
reliably, give the vector only. Never let a CVSS
number override the rubric above in the client report.

## 4. OWASP Top 10:2025 and typical CWEs

| Category | Use for | Typical CWEs |
|---|---|---|
| A01:2025 Broken Access Control | IDOR/BOLA, missing auth on routes, privilege escalation, mass assignment, CORS, open redirect, **SSRF** | CWE-284, 285, 639, 862, 863, 915, 601, 918, 942 |
| A02:2025 Security Misconfiguration | Debug mode, source maps, default creds, headers, exposed env vars, verbose errors | CWE-16, 200, 489, 540, 1004 |
| A03:2025 Software Supply Chain Failures | Vulnerable/outdated deps, install scripts, unpinned CI actions, CDN without SRI, lockfiles | CWE-1104, 829, 494, 1357 |
| A04:2025 Cryptographic Failures | Weak hashing, secrets in query strings, TLS verification off, weak randomness | CWE-327, 328, 330, 295, 598 |
| A05:2025 Injection | SQL/NoSQL/command/template injection, XSS | CWE-89, 943, 78, 1336, 79 |
| A06:2025 Insecure Design | Business-logic and money flaws, client-trusted amounts, missing idempotency by design | CWE-602, 840, 837, 799 |
| A07:2025 Authentication Failures | Enumeration, brute force, weak/default JWT secrets, session issues, MFA bypass | CWE-204, 307, 798, 347, 384, 613 |
| A08:2025 Software or Data Integrity Failures | Unverified webhooks, unsigned updates, `pull_request_target` misuse, deserialization | CWE-345, 494, 502, 829 |
| A09:2025 Logging & Alerting Failures | No audit log for admin/money actions, secrets/PII in logs, no alerting | CWE-778, 532, 223 |
| A10:2025 Mishandling of Exceptional Conditions | Swallowed errors, fail-open on error, unhandled rejections, error paths that skip rollback or return 200 | CWE-390, 391, 636, 703, 755 |

Map to **ASVS 5.0** (`standards.asvs_5`, e.g. `v5.0.0-8.2.1`) only when you are sure of the exact
requirement number; a wrong ASVS ID is worse than none.

## 5. The false-positive gate (refuter) — mandatory for Medium and above

Before a Medium/High/Critical finding goes into a report:

1. **List what would make it false.** Examples: an auth check in `middleware.ts` whose matcher covers
   the route; a wrapper like `withAuth()`; an RLS policy that blocks the query; the ORM parameterising
   the value; React escaping the output; validation upstream (zod schema at the edge); the endpoint
   not being deployed; a feature flag that is off in production.
2. **Look for each one in the code** (open the files; search for the wrapper, matcher, policy).
3. **Record the result** in `refutation`: `attempted: true`, `checked: [...]`, `result`:
   - `stands` — nothing blocks it; keep the severity;
   - `downgraded` — a partial control exists; lower the severity and say why;
   - `refuted` — a control fully blocks it; **do not report it as a finding**; list it under
     "Rejected candidates" with the reason, and add it to `rejected` in `findings.json` (format in
     `references/findings-format.md`) with every file that proves it wrong, so the next audit does
     not raise it again. If it is safe only because every caller is guarded, fill in `callers_of`.
4. **Independent check (when you can):** if your agent can start sub-agents, give each High/Critical
   finding to a fresh sub-agent with only the finding's location and claim (not your reasoning) and
   ask it to prove the finding wrong. Keep the finding only if it cannot.

## 6. Accepted risks — `.audit-ignore.yml`

Teams can accept a risk so it stops appearing as open. File at the repository root:

```yaml
# .audit-ignore.yml
- fingerprint: 3f9a1c2b7d4e5f60      # from findings.json (preferred), or:
  # id: SEC-004
  # path: app/api/health/route.ts
  reason: Health endpoint is intentionally public and returns no data.
  owner: platform-team
  expires: 2027-06-30               # re-opened automatically after this date
```

`findings_convert.py` applies it: matching findings get `status: accepted-risk` and a `suppressed`
block, are left out of SARIF, and appear in an **Accepted risks** table in reports. Expired entries
are ignored, so the finding comes back as open. Never add entries yourself; only the user may accept
a risk.
