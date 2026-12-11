"use client";
import { createClient } from "@supabase/supabase-js";

// Used by client components to read and update data directly
export const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY!
);
