import { NextRequest, NextResponse } from "next/server";
import { query } from "@/lib/db";

export async function GET(req: NextRequest) {
  if (req.nextUrl.searchParams.get("secret") !== process.env.CRON_SECRET) {
    return NextResponse.json({ error: "forbidden" }, { status: 403 });
  }
  await query("UPDATE orders SET status = 'expired' WHERE status = 'pending' AND created_at < now() - interval '1 day'");
  return NextResponse.json({ ok: true });
}
