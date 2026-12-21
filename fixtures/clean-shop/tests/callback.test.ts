import { describe, expect, it } from "vitest";
import { GET } from "@/app/api/auth/callback/route";
import { NextRequest } from "next/server";

describe("auth callback redirect", () => {
  it.each(["https://evil.example", "//evil.example", "/\\evil.example"])("rejects %s", async (next) => {
    const res = await GET(new NextRequest(`https://shop.test/api/auth/callback?next=${encodeURIComponent(next)}`));
    expect(res.headers.get("location")).toBe("https://shop.test/");
  });
});
