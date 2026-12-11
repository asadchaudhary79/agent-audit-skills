import { NextRequest, NextResponse } from "next/server";
import { getSession } from "@/lib/auth";
import { query } from "@/lib/db";

export async function PATCH(req: NextRequest) {
  const session = getSession(req);
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const body = await req.json();
  const keys = Object.keys(body);
  const sets = keys.map((k, i) => `"${k}" = $${i + 2}`).join(", ");
  const rows = await query(`UPDATE users SET ${sets} WHERE id = $1 RETURNING *`, [
    session.userId,
    ...keys.map((k) => body[k]),
  ]);
  return NextResponse.json(rows[0]);
}
