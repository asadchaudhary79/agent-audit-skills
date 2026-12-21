import "server-only";
import jwt from "jsonwebtoken";
import { NextRequest } from "next/server";

const SECRET = process.env.JWT_SECRET;
if (!SECRET || SECRET.length < 32) {
  throw new Error("JWT_SECRET must be set to at least 32 random characters");
}

export type Session = { userId: string; role: "user" | "admin"; sv: number };

export function signSession(s: Session): string {
  return jwt.sign(s, SECRET!, { algorithm: "HS256", expiresIn: "2h" });
}

export function getSession(req: NextRequest): Session | null {
  const token = req.cookies.get("session")?.value;
  if (!token) return null;
  try {
    return jwt.verify(token, SECRET!, { algorithms: ["HS256"] }) as Session;
  } catch {
    return null; // invalid or expired token: treated as signed out
  }
}

export const sessionCookie = {
  httpOnly: true,
  secure: true,
  sameSite: "lax" as const,
  path: "/",
  maxAge: 60 * 60 * 2,
};
