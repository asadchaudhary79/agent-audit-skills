# Client Production-Readiness Report — Template & Rules

File name: `OUTPUT_DIR/18-client-production-readiness-report.md`. Write it **last**, by summarising the
internal reports and `findings.json`. It will be sent outside the team and must be understandable by a
non-technical reader. Language: `CLIENT_REPORT_LANGUAGE`. Tone: professional, factual, calm, no blame
on previous developers.

## Safety rules (stricter than internal reports)

- **No** secret values, masked secret shapes, or key names that reveal a provider account.
- **No** exploit steps, request payloads, attacker walkthroughs, or exact vulnerable `file:line`.
  Describe the risk and the fix in plain words ("some admin pages can be opened without a login check").
- **No** internal people names, contributor stats or code excerpts.
- Every item maps to internal finding IDs in a small **Ref** column so the team can trace it.

## Structure (use exactly, with these icons)

```markdown
# Production Readiness Report — <Project name>
Prepared for: <CLIENT_NAME> · Prepared by: <PREPARED_BY> · Date: <YYYY-MM-DD> · Version reviewed: <short commit>

## 1. Executive summary
<4–6 plain-language lines: what was reviewed, overall condition, can it go live now.>

**Go-live status:** one of
- 🛑 **NOT READY for production** — blockers must be fixed first
- ⚠️ **READY WITH CONDITIONS** — can launch after the "Must fix" items
- ✅ **READY for production** — only improvements remain

| Priority | Count |
|---|---|
| 🔴 P0 — Blocker | n |
| 🟠 P1 — High | n |
| 🟡 P2 — Medium | n |
| 🟢 P3 — Low | n |

## 2. Priority legend
| Icon | Priority | Meaning | When |
|---|---|---|---|
| 🔴 | P0 — Blocker | Must be fixed before going live; real risk of data leak, money loss or outage | Before launch |
| 🟠 | P1 — High | Should be fixed before launch; serious risk or major quality issue | Before launch / launch week |
| 🟡 | P2 — Medium | Fix soon after launch | First 30 days |
| 🟢 | P3 — Low | Improvement / hardening | Backlog |
| ℹ️ | Note | Information or recommendation | — |

## 2b. 📊 Progress since the last review (only if `audit-diff.md` exists)
| | Total | 🔴 | 🟠 | 🟡/🟢 |
|---|---|---|---|---|
| ✅ Fixed | n | n | n | n |
| ⏳ Still open | n | n | n | n |
| 🆕 New | n | n | n | n |
| ↩️ Came back | n | n | n | n |
One or two plain sentences on the trend.

## 3. Health overview
| Area | Status | Summary |
|---|---|---|
| 🔐 Security | ✅ Good / ⚠️ Needs work / ❌ Critical | one line |
| 💳 Payments & duplicate-charge protection | … | … |
| 🗄️ Database | … | … |
| 🏗️ Architecture | … | … |
| 🧹 Code quality | … | … |
| ⚡ Performance | … | … |
| 🧪 Testing | … | … |
| 🚀 Deployment & infrastructure | … | … |
| 📈 Monitoring & logging | … | … |
| 📦 Third-party libraries | … | … |
| ⚖️ Privacy & compliance | … | … |
| 📚 Documentation | … | … |
(Omit rows that were not in scope and say so in section 11.)

## 4. 🛑 Must be done BEFORE production
All P0 items, then P1, most important first. For each:

### 🔴 P0-01 · <Short plain title>
- **Area:** 🔐 Security
- **What we found:** 1–2 plain sentences.
- **Why it matters (business impact):** data / money / users / reputation / legal.
- **What we will do:** the fix in plain words.
- **Effort:** S / M / L / XL (rough hours or days)
- **Needs from client:** access, decision, budget, vendor account — or "Nothing".
- **Ref:** SEC-003, DATA-007

(Group under area sub-headings if more than 10 items.)

## 5. 📅 Recommended within 30 days after launch
| # | | Area | Item | Impact | Effort | Ref |
|---|---|---|---|---|---|---|
| P2-01 | 🟡 | … | … | … | … | … |

## 6. 🧭 Longer-term improvements
P3 items and architecture/database improvements, short table.

## 7. ✅ What is already in good shape
Bullet list of real strengths (gives a balanced picture).

## 8. 📋 Pre-launch checklist
- [ ] All 🔴 P0 items fixed and re-verified
- [ ] All 🟠 P1 items fixed or formally accepted by the client (with reason)
- [ ] Exposed or old keys rotated
- [ ] Production environment variables set; no test/dev keys in production
- [ ] Database migrations applied; backups and restore verified
- [ ] HTTPS, domain/SSL and security headers configured
- [ ] Error tracking, logging and uptime monitoring active
- [ ] Critical flows tested on staging (login, permissions, payments, data deletion)
- [ ] Payments: no double charge / double fulfilment, verified on staging with duplicate and parallel requests
- [ ] Payment webhooks verified; live keys only in production; test events rejected
- [ ] Rate limits / cost limits on SMS, email and AI features
- [ ] Privacy policy, terms and applicable compliance items in place
- [ ] Rollback plan ready
- [ ] <project-specific items found in the audit>

## 9. 🤝 Decisions and inputs needed from the client
1. <Question/decision> — why it is needed — options — suggested deadline.

## 10. 🗓️ Suggested timeline
Phased plan (e.g. Week 1: P0 · Week 2: P1 + re-test · Launch · First 30 days: P2) with a total effort
**range**, clearly marked as an estimate.

## 11. Scope & limitations
What was reviewed and what was not (e.g. live penetration testing, load testing, infrastructure outside
the repository). Compliance notes are an engineering review, not legal advice.
```

## Final self-check

Re-read the file as the client: remove jargon; confirm no secret, exploit detail, file path or person
name leaked; every item has a priority icon and a Ref; counts in section 1 match the items listed.
