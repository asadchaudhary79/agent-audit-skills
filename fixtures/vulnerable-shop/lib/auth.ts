import jwt from "jsonwebtoken";
import { NextRequest } from "next/server";

const SECRET = process.env.JWT_SECRET || "changeme";

export type Session = { userId: string; role: "user" | "admin" };

export function signSession(s: Session): string {
  return jwt.sign(s, SECRET, { expiresIn: "30d" });
}

export function getSession(req: NextRequest): Session | null {
  const token = req.cookies.get("session")?.value;
  if (!token) return null;
  try {
    return jwt.verify(token, SECRET) as Session;
  } catch {
    return null;
  }
}
