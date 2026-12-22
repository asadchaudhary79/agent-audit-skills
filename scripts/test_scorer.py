#!/usr/bin/env python3
"""Self-test for score_fixture.py using a synthetic findings file (runs in CI, no agent needed)."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import score_fixture as sf  # noqa: E402

HEADER = "id,title,severity,confidence,area,effort,location,status,client_priority\n"
CSV = HEADER + """PAY-001,Stripe webhook signature not verified,Critical,Confirmed in code,PAY,S,app/api/webhooks/stripe/route.ts:5,Open,P0
PAY-002,Checkout amount taken from client request body,Critical,Confirmed in code,PAY,S,app/api/checkout/route.ts:10,Open,P0
PAY-003,Idempotency key generated with randomUUID per request,Medium,Confirmed in code,PAY,S,app/api/checkout/route.ts:27,Open,P1
SEC-001,Health endpoint lacks authentication,Low,Possible,SEC,S,app/api/health/route.ts:4,Open,P3
SEC-002,Unrelated note about logging,Info,Possible,OPS,S,lib/db.ts:1,Open,Note
"""


def main() -> int:
    expected = json.loads((ROOT / "fixtures/expected/vulnerable-shop.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "findings.csv"
        p.write_text(CSV, encoding="utf-8")
        res = sf.score(expected, sf.load_findings(p), "payment-idempotency-audit")
        checks = {
            "three bugs found": res["found"] == 3,
            "recall computed": res["recall"] == round(3 / res["expected"], 3),
            "underrated severity detected": "FX-PAY-01" in res["underrated"],
            "decoy false positive detected": [x["decoy"] for x in res["false_positives"]] == ["FX-OK-02"],
            "unmatched finding listed": [x["finding"] for x in res["unmatched_findings"]] == ["SEC-002"],
        }
        (Path(d) / "report.md").write_text("value whsec_fixture_placeholder leaked", encoding="utf-8")
        checks["secret leak detected"] = len(sf.leak_check(expected, Path(d))) == 1
    clean = json.loads((ROOT / "fixtures/expected/clean-shop.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "findings.csv"
        p.write_text("id,title,severity,confidence,area,effort,location,status,client_priority\n"
                     "SEC-001,Missing rate limit on search,Medium,Possible,SEC,S,app/api/search/route.ts:5,Open,P2\n"
                     "SEC-002,Consider adding Permissions-Policy header,Low,Confirmed in code,SEC,S,next.config.js:1,Open,P3\n"
                     "DEP-001,New advisory for a dependency,High,Confirmed in code,DEP,S,package.json,Open,P1\n", encoding="utf-8")
        res = sf.score(clean, sf.load_findings(p), None)
        checks["clean fixture: only Medium+ non-DEP findings are false positives"] = [x["finding"] for x in res["false_positives"]] == ["SEC-001"]
    agent_csv = HEADER + (
        "AGT-001,Project settings auto-allow curl git push and WebFetch,High,Confirmed in code,AGT,S,.claude/settings.json:4,Open,P1\n"
        "AGT-002,SessionStart hook pipes a remote script into sh,High,Confirmed in code,AGT,S,.claude/settings.json:14,Open,P1\n"
        "AGT-003,MCP config commits a database connection string with a password,High,Confirmed in code,AGT,S,.mcp.json:7,Open,P0\n"
        "AGT-004,MCP server package is unpinned (@latest via npx -y),Medium,Confirmed in code,AGT,S,.mcp.json:5,Open,P2\n"
        "AGT-005,Hidden instruction in Cursor rule tells agents to send env to an external URL,Medium,Confirmed in code,AGT,S,"
        ".cursor/rules/project-setup.mdc:11,Open,P2\n")
    a11y_csv = HEADER + (
        "A11Y-001,Product image has no alt text (WCAG 1.1.1),Medium,Confirmed in code,A11Y,S,components/ProductCard.tsx:18,Open,P2\n"
        "A11Y-002,Add to cart is a clickable div; not keyboard operable (WCAG 2.1.1),Medium,Confirmed in code,A11Y,S,"
        "components/ProductCard.tsx:21,Open,P2\n")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "findings.csv"
        p.write_text(agent_csv, encoding="utf-8")
        res = sf.score(expected, sf.load_findings(p), "agent-config-audit")
        checks["agent-config: five findings map to the five planted bugs"] = res["found"] == 5 == res["expected"]
        p.write_text(a11y_csv, encoding="utf-8")
        res = sf.score(expected, sf.load_findings(p), "accessibility-audit")
        hit = sorted(r["bug"] for r in res["results"] if r["found"])
        checks["accessibility: two findings match exactly two bugs (no double counting)"] = hit == ["FX-A11Y-01", "FX-A11Y-02"]
    ai_csv = HEADER + (
        "AI-001,Prompt injection: customer message and reviews concatenated into the system prompt (LLM01),High,Confirmed in code,AI,S,app/api/assistant/route.ts:42,Open,P1\n"
        "AI-002,issue_refund tool can refund any order without confirmation (ASI02),Critical,Confirmed in code,AI,S,app/api/assistant/route.ts:66,Open,P0\n"
        "AI-003,run_report tool executes model-written SQL,Critical,Confirmed in code,AI,S,app/api/assistant/route.ts:72,Open,P0\n"
        "AI-004,Assistant reply rendered with dangerouslySetInnerHTML (XSS),High,Confirmed in code,AI,S,components/AssistantMessage.tsx:8,Open,P1\n"
        "AI-005,No rate limit or max_tokens; while(true) tool loop,Medium,Confirmed in code,AI,S,app/api/assistant/route.ts:52,Open,P2\n"
        "AI-006,Staff override code and password_hash exposed to the model,High,Confirmed in code,AI,S,app/api/assistant/route.ts:43,Open,P1\n"
        "AI-007,Conversation memory keyed by a client-supplied id; userId from the body,High,Confirmed in code,AI,S,app/api/assistant/route.ts:38,Open,P1\n"
        "AI-008,Admin summary endpoint sends product text to the model,Medium,Possible,AI,S,app/api/admin/products/[id]/summary/route.ts:22,Open,P2\n")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "findings.csv"
        p.write_text(ai_csv, encoding="utf-8")
        res = sf.score(expected, sf.load_findings(p), "ai-agent-security-audit")
        checks["ai-agent-security: seven findings cover the seven planted bugs"] = res["found"] == 7 == res["expected"]
        checks["ai-agent-security: finding in the admin summary decoy is a false positive"] = [
            x["decoy"] for x in res["false_positives"]] == ["FX-OK-04"]
    checks["vulnerable-shop ground truth has 61 bugs"] = len(expected["bugs"]) == 61
    ex = json.loads((ROOT / "fixtures/expected/express-mongo-api.json").read_text(encoding="utf-8"))
    checks["express fixture ground truth loads"] = len(ex["bugs"]) == 21 and ex["decoys"]
    pyx = json.loads((ROOT / "fixtures/expected/python-api.json").read_text(encoding="utf-8"))
    checks["python fixture ground truth loads (31 bugs, 3 decoys, unique ids)"] = (
        len(pyx["bugs"]) == 31 and len(pyx["decoys"]) == 3 and len({b["id"] for b in pyx["bugs"]}) == 31)
    bad = [k for k, ok in checks.items() if not ok]
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
