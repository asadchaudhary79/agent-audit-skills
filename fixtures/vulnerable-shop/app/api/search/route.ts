import { NextRequest, NextResponse } from "next/server";
import { query } from "@/lib/db";

export async function GET(req: NextRequest) {
  const q = req.nextUrl.searchParams.get("q") ?? "";
  const sort = req.nextUrl.searchParams.get("sort") ?? "name";
  const rows = await query(`SELECT id, name, price FROM products WHERE name ILIKE '%${q}%' ORDER BY ${sort}`);
  return NextResponse.json(rows);
}
