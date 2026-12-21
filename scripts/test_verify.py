#!/usr/bin/env python3
"""Self-test for shared/scripts/verify_findings.py against fixtures/vulnerable-shop (CI, no agent)."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "fixtures" / "vulnerable-shop"
sys.path.insert(0, str(ROOT / "shared" / "scripts"))
import verify_findings as vf  # noqa: E402

IDOR = 'const rows = await query("SELECT * FROM orders WHERE id = $1", [params.id]);'


def f(fid, path, line=None, snippet=None, **extra):
    d = {"id": fid, "title": fid, "severity": "high", "confidence": "confirmed-code", "area": "SEC",
         "status": "open", "locations": [{"path": path, **({"line": line} if line else {})}] if path else []}
    if snippet is not None:
        d["evidence"] = {"snippet": snippet}
    d.update(extra)
    return d


CASES = {
    "SEC-001": (f("SEC-001", "app/api/orders/[id]/route.ts", 8, IDOR), "verified"),
    "SEC-002": (f("SEC-002", "app/api/orders/[id]/missing.ts", 8, IDOR), "location-missing"),
    "SEC-003": (f("SEC-003", "app/api/orders/[id]/route.ts", 999), "line-out-of-range"),
    "SEC-004": (f("SEC-004", "app/api/orders/[id]/route.ts", 8, "await db.orders.findMany({ where: {} })"), "snippet-mismatch"),
    "SEC-005": (f("SEC-005", "app/api/orders/[id]/route.ts", 1, IDOR), "line-out-of-range"),
    "SEC-006": (f("SEC-006", "lib/auth.ts", 4, 'const SECRET = process.env.JWT_SECRET || "changeme";',
                  evidence={"snippet": 'const SECRET = process.env.JWT_SECRET || "changeme";',
                            "output": "DATABASE_URL=postgres://shop:realpass99@db.internal:5432/shop"}), "snippet-mismatch"),
    "TEST-001": (f("TEST-001", None), "not-checked"),
    "SEC-007": (f("SEC-007", "app/api/search/route.ts", None,
                  "const rows = await query(`SELECT id, name, price FROM products WHERE name ILIKE '%${q}%' ORDER BY ${sort}`);"), "verified"),
}


def run(extra_args):
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        doc = {"schema_version": "1.0", "project": {"name": "t"}, "generated_at": "x",
               "findings": [c[0] for c in CASES.values()]}
        (out / "findings.json").write_text(json.dumps(doc), encoding="utf-8")
        sys.argv = ["x", str(out), "--root", str(FIX), *extra_args]
        rc = vf.main()
        return rc, {x["id"]: x for x in json.loads((out / "findings.json").read_text())["findings"]}


def main() -> int:
    checks = {}
    rc, res = run([])
    for fid, (_, want) in CASES.items():
        checks[f"{fid} -> {want}"] = res[fid]["verification"]["status"] == want
    checks["exit code 1 when something fails"] = rc == 1
    checks["failed open finding downgraded"] = res["SEC-004"]["status"] == "needs-verification"
    checks["verified finding stays open"] = res["SEC-001"]["status"] == "open"
    checks["secret detail names the kind, not the value"] = "realpass99" not in res["SEC-006"]["verification"]["detail"]
    _, res2 = run(["--fix-lines"])
    checks["--fix-lines moves line to the snippet"] = (res2["SEC-005"]["verification"]["status"] == "verified"
                                                      and res2["SEC-005"]["locations"][0]["line"] == 8)
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
