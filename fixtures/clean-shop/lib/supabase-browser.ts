"use client";
import { createClient } from "@supabase/supabase-js";

// Public anon key: access is enforced by RLS policies (see supabase/migrations).
export const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
);
