import "server-only";
import OpenAI from "openai";

export const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

// Pinned model snapshot: a model change is a reviewed code change
export const MODEL = "gpt-4o-2024-08-06";
