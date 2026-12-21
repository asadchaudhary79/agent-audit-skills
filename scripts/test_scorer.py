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

CSV = """id,title,severity,confidence,area,effort,location,status,client_priority
PAY-001,Stripe webhook signature not verified,Critical,Confirmed in code,PAY,S,app/api/webhooks/stripe/route.ts:5,Open,P0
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
    ex = json.loads((ROOT / "fixtures/expected/express-mongo-api.json").read_text(encoding="utf-8"))
    checks["express fixture ground truth loads"] = len(ex["bugs"]) == 21 and ex["decoys"]
    bad = [k for k, ok in checks.items() if not ok]
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
