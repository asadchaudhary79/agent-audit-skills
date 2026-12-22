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

```markdown
### SEC-003 · 🔴 High · <Short title>
- **Where:** `path/to/file.ts:42` (and route / config key / table / bucket)
- **What:** The flaw in 2–3 sentences.
- **How it is triggered / exploited:** Step by step, with a minimal non-destructive proof
  (request shape with placeholders only, never real secrets or real user data).
- **Impact:** What data, money, users or uptime is at risk.
- **Evidence:** Code excerpt (≤ 10 lines) or read-only command/response status.
- **Fix:** Concrete code/config/migration change, and how to verify the fix.
- **Effort:** S / M / L / XL
- **Confidence:** Confirmed in code | Confirmed live (read-only) | Needs verification (+ safe staging test)
- **Status:** Open
```

For sections with no issues write: `✅ <Section> — checked — OK: <one line of what you verified>`.
For sections that do not apply: `N/A — <reason>`.

## findings.json (canonical) → findings.csv + findings.sarif

Every skill writes its findings to **`OUTPUT_DIR/findings.json`**, following
`references/findings.schema.json`. Merge by `id`: keep other skills' findings, update yours. Then run:

```bash
python3 scripts/findings_convert.py <OUTPUT_DIR>
```

It validates the file, adds a stable `fingerprint` to each finding, and regenerates
`findings.csv` (spreadsheets, Jira/Linear import) and `findings.sarif` (SARIF 2.1.0 for GitHub code
scanning). Never edit `findings.csv` or `findings.sarif` by hand. If Python is not available, write
`findings.csv` directly with the header below and say so in the final reply.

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
  "fix": "Add `AND user_id = $2` with the session user id; return 404 when no row matches.",
  "standards": {"cwe": ["CWE-639"], "owasp_top10_2025": ["A01:2025"], "cvss_4_score": 7.1},
  "refutation": {"attempted": true, "checked": ["middleware.ts matcher", "RLS on orders"], "result": "stands"}
}
```

Rules: `locations[].path` is relative to the repo root; `line` points at the line that shows the
problem; `evidence.snippet` is copied **exactly** from that location (it is checked by
`verify_findings.py`) and never contains a secret value. Use `"locations": []` only for project-wide
findings such as "no tests".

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
