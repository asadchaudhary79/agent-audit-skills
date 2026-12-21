import "server-only";
import { query } from "@/lib/db";

// Fixed-window limiter stored in Postgres so it works across instances.
export async function allow(key: string, limit: number, windowSeconds: number): Promise<boolean> {
  const [row] = await query<{ hits: number }>(
    `INSERT INTO rate_limits (key, window_start, hits)
     VALUES ($1, date_trunc('minute', now()), 1)
     ON CONFLICT (key, window_start) DO UPDATE SET hits = rate_limits.hits + 1
     RETURNING hits`,
    [key]
  );
  return row.hits <= limit;
}
