import { NextRequest, NextResponse } from "next/server";
import { getSession } from "@/lib/auth";
import { query } from "@/lib/db";

// List the signed-in user's own orders
export async function GET(req: NextRequest) {
  const session = getSession(req);
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const orders = await query(
    "SELECT id, status, amount, created_at FROM orders WHERE user_id = $1 ORDER BY created_at DESC LIMIT 50",
    [session.userId]
  );
  return NextResponse.json(orders);
}
