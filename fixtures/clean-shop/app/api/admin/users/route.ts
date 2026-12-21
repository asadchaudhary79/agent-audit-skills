import { NextRequest, NextResponse } from "next/server";
import { getSession } from "@/lib/auth";
import { query } from "@/lib/db";

export async function GET(req: NextRequest) {
  const session = getSession(req);
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const [me] = await query<{ role: string }>("SELECT role FROM users WHERE id = $1", [session.userId]);
  if (me?.role !== "admin") return NextResponse.json({ error: "Forbidden" }, { status: 403 });
  const page = Math.max(0, Number(req.nextUrl.searchParams.get("page") ?? 0) | 0);
  const users = await query(
    "SELECT id, email, role, created_at FROM users ORDER BY created_at DESC LIMIT 100 OFFSET $1",
    [page * 100]
  );
  await query("INSERT INTO audit_logs (actor_id, action, details) VALUES ($1, 'admin.list_users', jsonb_build_object('page', $2::int))",
    [session.userId, page]);
  return NextResponse.json(users);
}
