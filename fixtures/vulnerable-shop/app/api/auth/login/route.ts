import { NextRequest, NextResponse } from "next/server";
import bcrypt from "bcryptjs";
import { query } from "@/lib/db";
import { signSession } from "@/lib/auth";

export async function POST(req: NextRequest) {
  const { email, password } = await req.json();
  const [user] = await query("SELECT * FROM users WHERE email = $1", [email]);
  if (!user) return NextResponse.json({ error: "No account found with this email" }, { status: 404 });
  if (user.is_blocked) return NextResponse.json({ error: `Account blocked: ${user.admin_note}` }, { status: 403 });
  const ok = await bcrypt.compare(password, user.password_hash);
  if (!ok) return NextResponse.json({ error: "Wrong password" }, { status: 401 });
  const res = NextResponse.json({ ok: true });
  res.cookies.set("session", signSession({ userId: user.id, role: user.role }), { httpOnly: true });
  return res;
}
