import { NextRequest, NextResponse } from "next/server";
import bcrypt from "bcryptjs";
import { z } from "zod";
import { query } from "@/lib/db";
import { signSession, sessionCookie } from "@/lib/auth";
import { allow } from "@/lib/rate-limit";

const Body = z.object({ email: z.email().max(254), password: z.string().min(1).max(200) });
const DUMMY_HASH = "$2b$12$C6UzMDM.H6dfI/f/IKcEeO5w0v1Q6e8cQ9n8bH2b9r5g7h3j1k2lS";
const GENERIC = { error: "Invalid email or password" };

export async function POST(req: NextRequest) {
  const parsed = Body.safeParse(await req.json());
  if (!parsed.success) return NextResponse.json(GENERIC, { status: 401 });
  const { email, password } = parsed.data;
  if (!(await allow(`login:${email.toLowerCase()}`, 10, 60))) {
    return NextResponse.json({ error: "Too many attempts, try again later" }, { status: 429 });
  }
  const [user] = await query("SELECT id, role, password_hash, status FROM users WHERE email = lower($1)", [email]);
  const ok = await bcrypt.compare(password, user?.password_hash ?? DUMMY_HASH);
  if (!user || !ok || user.status !== "active") return NextResponse.json(GENERIC, { status: 401 });
  const res = NextResponse.json({ ok: true });
  res.cookies.set("session", signSession({ userId: user.id, role: user.role, sv: 1 }), sessionCookie);
  return res;
}
