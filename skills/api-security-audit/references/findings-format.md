# Findings Format, Severity and Priority

## Severity (internal reports)

| Icon | Severity | Meaning |
|---|---|---|
| 🔴 | **Critical** | Remote/unauthenticated compromise, mass data leak, money theft, double charge, data loss, production outage |
| 🔴 | **High** | Auth bypass, privilege escalation, sensitive data exposure, cost abuse at scale, architecture/data flaw that corrupts data or blocks scaling |
| 🟠 | **Medium** | Needs an account or specific conditions; partial data; significant maintainability or performance cost |
| 🟢 | **Low** | Hardening, cleanup, consistency |
| ℹ️ | **Info** | Design notes, observations, no direct impact |

See `severity-rubric.md` for how to choose a level, calibration examples, CVSS 4.0 vectors and the
OWASP Top 10:2025 / CWE mapping.

**Confidence:** `Confirmed live (read-only)` · `Confirmed in code` · `Possible — needs verification`
**Effort:** `S` (< 2h) · `M` (≤ 1 day) · `L` (≤ 1 week) · `XL` (> 1 week)
**Status:** `Open` · `Fixed` · `Accepted risk` · `Needs verification` · `Won't fix`

## Finding ID prefixes

| Prefix | Area | Prefix | Area |
|---|---|---|---|
| `SEC-` | Security | `PERF-` | Performance |
| `PAY-` | Payments & idempotency | `TEST-` | Testing |
| `DATA-` | Database | `OPS-` | DevOps, CI/CD, observability |
| `ARCH-` | Architecture & tech stack | `DEP-` | Dependencies & supply chain |
| `QUAL-` | Code quality & tech debt | `DOC-` | Documentation |
| `CMP-` | Compliance & privacy | `CHG-` | Change/PR review |
| `API-` | API security (OWASP API Top 10) | `THR-` | Threat model (unmitigated threats) |
| `TEN-` | Multi-tenant isolation | `AGT-` | AI agent configuration (hooks, MCP, instructions) |
| `A11Y-` | Accessibility (WCAG 2.2 AA) | `AI-` | AI features and agents in the app (prompt injection, tools, output handling) |

Number sequentially per prefix (`SEC-001`, `SEC-002`…). Never reuse an ID for a different issue.

## Finding template (internal reports)

Write every finding so a developer who has never seen the code can fix it without asking you.
Explain **what is wrong**, show **the current code next to the fixed code**, and give the rule that
stops the same bug from coming back.

````markdown
### SEC-003 · 🔴 High · <Short title>

| Where | Confidence | Effort | Status | Standards |
|---|---|---|---|---|
| `path/to/file.ts:42` (route / config key / table) | Confirmed in code | S | Open | CWE-639 · A01:2025 |

**What is wrong.** The flaw in 2–3 plain sentences. Name the missing control.

**How it is triggered.** Step by step, with a minimal non-destructive proof (request shape with
placeholders only, never real secrets or real user data).

**Impact.** What data, money, users or uptime is at risk, and for whom.

**❌ Current code** (`path/to/file.ts:42`)
```ts
<exact code from the file, ≤ 10 lines>
```

**✅ Fixed code**
```ts
<the same code, corrected, ≤ 15 lines>
```

**Why this fix works.** One or two sentences.

**Do**
- <rule to follow next time>

**Don't**
- <pattern to avoid>

**How to verify the fix.** The test to add or the request to repeat, and the expected result.

**Checked before reporting.** Controls you looked for that would make this a false positive.
````

Rules for the fix section:

- **Current code** is copied exactly from the file (it is the evidence). **Fixed code** is the same
  lines changed as little as possible, in the project's own style and libraries. Use placeholders
  such as `process.env.STRIPE_WEBHOOK_SECRET`; never write a real secret.
- If the fix is a config, migration or dependency change, show that file instead (`yaml`, `sql`,
  `json`). If a correct fix needs a design decision, show the safest option and say what to decide.
- **Do / Don't** are general rules (one line each, 1–3 of each), not a repeat of the fix.
- **How to verify** must be something a developer can run: a unit test, a curl with placeholders, a
  scanner rule, or a query.
- Keep the same structure in `findings.json` (`trigger`, `fix_example`, `guidance`, `verify_fix`), so
  `findings.html`, the SARIF help text and the CI summary show it too.

For sections with no issues write: `✅ <Section> — checked — OK: <one line of what you verified>`.
For sections that do not apply: `N/A — <reason>`.

## findings.json (canonical) → findings.csv + findings.sarif

Every skill writes its findings to **`OUTPUT_DIR/findings.json`**, following
`references/findings.schema.json`. Merge by `id`: keep other skills' findings, update yours. Then run:

```bash
python3 scripts/findings_convert.py <OUTPUT_DIR>
```

It validates the file, adds a stable `fingerprint` to each finding, and regenerates
`findings.csv` (spreadsheets, Jira/Linear import), `findings.sarif` (SARIF 2.1.0 for GitHub code
scanning, with the fix and code in each rule's help) and `findings.html` (one offline page with every
finding, its current and fixed code, and filters). Never edit `findings.csv` or `findings.sarif` by hand. If Python is not available, write
`findings.csv` directly with the header below and say so in the final reply.

**GitHub issues (only when the user asks for tickets).** `python3 scripts/issues_export.py <OUTPUT_DIR>
--repo <owner/name>` writes a preview to `OUTPUT_DIR/issues/` (one Markdown body per open finding at
medium or above, with severity/area labels, a link to the line, the fix and before/after code). It
sends nothing. Show the user how many issues it would open; only after they say yes, run it again with
`--create` (uses the logged-in `gh` CLI). A hidden fingerprint in each body stops later runs from
opening duplicates. Never run `--create` on your own initiative.

Minimal finding:

```json
{
  "id": "SEC-003",
  "title": "Order API returns any user's order (IDOR)",
  "severity": "high",
  "confidence": "confirmed-code",
  "area": "SEC",
  "effort": "S",
  "status": "open",
  "locations": [{"path": "app/api/orders/[id]/route.ts", "line": 9, "symbol": "GET /api/orders/[id]"}],
  "evidence": {"snippet": "const rows = await query(\"SELECT * FROM orders WHERE id = $1\", [params.id]);"},
  "impact": "Any signed-in user can read every order, including other customers' addresses.",
  "description": "GET /api/orders/[id] checks that a user is signed in but not that the order is theirs.",
  "trigger": "Sign in as any user, then request /api/orders/<another order id>.",
  "fix": "Add `AND user_id = $2` with the session user id; return 404 when no row matches.",
  "fix_example": {
    "language": "ts",
    "before": "const rows = await query(\"SELECT * FROM orders WHERE id = $1\", [params.id]);",
    "after": "const rows = await query(\n  \"SELECT * FROM orders WHERE id = $1 AND user_id = $2\",\n  [params.id, session.userId]\n);",
    "why": "The database only returns the order when it belongs to the signed-in user."
  },
  "guidance": {
    "do": ["Scope every query by the owner or tenant taken from the session"],
    "dont": ["Trust an id from the URL or body to decide what a user may read"]
  },
  "verify_fix": "Add a test: user B requests user A's order and gets 404.",
  "standards": {"cwe": ["CWE-639"], "owasp_top10_2025": ["A01:2025"], "cvss_4_score": 7.1},
  "refutation": {"attempted": true, "checked": ["middleware.ts matcher", "RLS on orders"], "result": "stands"}
}
```

Rules: `locations[].path` is relative to the repo root; `line` points at the line that shows the
problem; `evidence.snippet` is copied **exactly** from that location (it is checked by
`verify_findings.py`) and never contains a secret value. Use `"locations": []` only for project-wide
findings such as "no tests".

**Rejected candidates.** What the false-positive gate refuted goes in a top-level `rejected` list next
to `findings`:

```json
"rejected": [{
  "title": "Admin users route has no auth check",
  "area": "SEC",
  "locations": [{"path": "app/api/admin/users/route.ts", "line": 4}],
  "reason": "middleware.ts requires the admin role for every /api/admin route.",
  "controls": [{"path": "middleware.ts", "note": "matcher covers /api/admin/:path*"}]
}, {
  "title": "deleteUser() does not check the caller's role",
  "area": "SEC",
  "locations": [{"path": "lib/users.ts", "line": 12, "symbol": "deleteUser"}],
  "reason": "Its only caller is an admin route behind requireAdmin().",
  "controls": [{"path": "app/api/admin/users/route.ts", "note": "calls requireAdmin() first"}],
  "callers_of": ["deleteUser"]
}]
```

List **every** file the rejection relies on in `controls` (it may be the same file as the location).
`findings_convert.py` stores a hash of each file; the next audit skips the entry while all of them are
unchanged and rechecks it when one changes.

If the code is safe only because of **who calls it**, name the function in `callers_of`, plus any wrapper
it is reached through. The script records every file that mentions it, and the entry is rechecked when
a new file does or a known caller changes. It is a text search: it cannot see calls through an alias or
a name built at runtime, so if the function is reached that way, do not reject the finding on its callers.

A rejection means "not a bug". A real problem the team
decides to live with is an accepted risk (`.audit-ignore.yml`), never a rejection.

CSV header (generated):

```csv
id,title,severity,confidence,area,effort,location,status,client_priority
```

## Client priority mapping

| Internal severity | Client priority |
|---|---|
| 🔴 Critical | 🔴 **P0 — Blocker** |
| 🔴 High | 🔴 **P0** if exploitable or causes data/money loss before launch, else 🟠 **P1** |
| 🟠 Medium | 🟠 **P1** if it affects money, auth, personal data or launch stability, else 🟡 **P2** |
| 🟢 Low | 🟢 **P3** |
| ℹ️ Info | ℹ️ **Note** |

Use judgement and note any deviation from this mapping.

## Health score (1–5)

`5` excellent · `4` good, minor issues · `3` acceptable, needs work · `2` poor, real risk · `1` critical.
Always give a one-line justification with each score.
