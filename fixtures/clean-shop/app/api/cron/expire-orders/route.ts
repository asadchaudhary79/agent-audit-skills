import { NextRequest, NextResponse } from "next/server";
import { query } from "@/lib/db";
import { safeEqual } from "@/lib/secrets";

export async function POST(req: NextRequest) {
  const auth = req.headers.get("authorization") ?? "";
  const expected = `Bearer ${process.env.CRON_SECRET ?? ""}`;
  if (!process.env.CRON_SECRET || !safeEqual(auth, expected)) {
    return NextResponse.json({ error: "forbidden" }, { status: 403 });
  }
  const rows = await query(
    "UPDATE orders SET status = 'expired' WHERE status = 'pending' AND created_at < now() - interval '1 day' RETURNING id"
  );
  return NextResponse.json({ expired: rows.length });
}
