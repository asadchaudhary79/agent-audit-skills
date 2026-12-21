import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { getSession } from "@/lib/auth";
import { query } from "@/lib/db";

const Profile = z.strictObject({
  full_name: z.string().trim().min(1).max(120).optional(),
  avatar_url: z.url().max(500).optional(),
});

export async function PATCH(req: NextRequest) {
  const session = getSession(req);
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const parsed = Profile.safeParse(await req.json());
  if (!parsed.success) return NextResponse.json({ error: "Invalid input" }, { status: 400 });
  const { full_name = null, avatar_url = null } = parsed.data;
  const [row] = await query(
    `UPDATE profiles SET full_name = COALESCE($2, full_name), avatar_url = COALESCE($3, avatar_url), updated_at = now()
     WHERE user_id = $1 RETURNING full_name, avatar_url`,
    [session.userId, full_name, avatar_url]
  );
  return NextResponse.json(row);
}
