import { timingSafeEqual } from "node:crypto";
import { env } from "@/lib/env";

// Guard for /api/cron/* handlers. Vercel sends `Authorization: Bearer <CRON_SECRET>`.
// In production a missing secret rejects every request (fail closed); only
// outside production does a missing secret allow calls, for local testing.
export function cronAuthorized(req: Request): boolean {
  if (!env.CRON_SECRET) return !env.isProd;
  const given = Buffer.from(req.headers.get("authorization") ?? "");
  const want = Buffer.from(`Bearer ${env.CRON_SECRET}`);
  return given.length === want.length && timingSafeEqual(given, want);
}
