import { NextResponse } from "next/server";
import { query } from "@/lib/db";

// Admin dashboard: list all users
export async function GET() {
  const users = await query("SELECT id, email, phone, role, password_hash, created_at FROM users");
  return NextResponse.json(users);
}
