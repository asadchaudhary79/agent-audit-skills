---
layout: ../../layouts/DocsLayout.astro
title: Client readiness report
description: A plain-language report that tells a client what must happen before production, with priorities and a go-live status.
editPath: src/pages/docs/client-report.md
---

The `client-readiness-report` skill writes `18-client-production-readiness-report.md`. It summarises the internal reports and `findings.json` for a reader who isn't technical.

```text
Write the client production-readiness report. Client is Acme Health, prepared by DevStitch.
Client report in German.
```

Run it **after** the audits you want it to cover. If no audit exists yet, it tells you and offers to run `quick-project-scan` or the relevant audits first. It never invents findings.

## How the go-live status is decided

| Open items | Status |
|---|---|
| Any P0 | 🛑 **Not ready** |
| No P0, but at least one P1 | ⚠️ **Ready with conditions** |
| Only P2 and P3 | ✅ **Ready** |

## What it contains

<figure class="shot"><a href="/sample-report/"><img src="/docs/sample-client-report.webp" alt="Sample client production-readiness report showing a Not ready status and P0 to P3 counts" width="1200" height="820" loading="lazy" decoding="async" /></a><figcaption>The <a href="/sample-report/#client">sample client report</a>, built from the vulnerable-shop test app. Download it as a PDF from that page.</figcaption></figure>

1. **Executive summary** with the go-live status: 🛑 *Not ready*, ⚠️ *Ready with conditions*, or ✅ *Ready*.
2. **Priority legend**: 🔴 P0 Blocker · 🟠 P1 High · 🟡 P2 Medium · 🟢 P3 Low.
3. **📊 Progress since the last review**, if an earlier audit exists (from `audit-diff.md`).
4. **Health overview** by area.
5. **🛑 Must be done before production**: each item with business impact, effort and a reference to internal finding IDs.
6. **📅 Recommended within 30 days after launch.**
7. **🧭 Longer-term improvements.**
8. **✅ What is already in good shape.**
9. **📋 Pre-launch checklist.**
10. **🤝 Decisions and inputs needed from the client.**
11. **🗓️ Suggested timeline** and **scope and limitations**.

## Safe to send

The client report is stricter than internal reports:

- no secret values or key names that reveal an account;
- no exploit steps, payloads or exact vulnerable `file:line`. Risks are described in plain words, for example "some admin pages can be opened without a login check";
- no internal people's names or code excerpts;
- every item keeps a small **Ref** column (for example `SEC-003`) so your team can trace it.

<div class="callout tip"><b>Different languages for different readers</b><p>You can keep the internal reports in one language and the client report in another: "report in Roman Urdu, client report in English".</p></div>
