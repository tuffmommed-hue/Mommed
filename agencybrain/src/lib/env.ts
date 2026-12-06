import { z } from "zod";

// The single reader of process.env. Required values fail the boot; optional
// providers set capability flags so features degrade instead of crashing.

const blank = (v: unknown) => (typeof v === "string" && v.trim() === "" ? undefined : v);
const optional = <T extends z.ZodType>(schema: T) => z.preprocess(blank, schema.optional());

const schema = z.object({
  NODE_ENV: z.enum(["development", "test", "production"]).default("development"),

  // Required
  DATABASE_URL: z.string({ error: "DATABASE_URL is required (Neon connection string)" }).min(1, "DATABASE_URL is required (Neon connection string)"),
  BETTER_AUTH_SECRET: z.string({ error: "BETTER_AUTH_SECRET is required (openssl rand -base64 32)" }).min(32, "BETTER_AUTH_SECRET must be at least 32 characters"),
  APP_URL: z.string({ error: "APP_URL is required, e.g. http://localhost:3000" }).url("APP_URL must be a full URL, e.g. http://localhost:3000"),

  // Dev only: "host:port/path" of a local WebSocket-to-Postgres proxy, so the
  // Neon driver can talk to a plain local Postgres. Ignored in production.
  NEON_LOCAL_PROXY: optional(z.string()),

  // Optional: Google OAuth (sign-in and Drive)
  GOOGLE_CLIENT_ID: optional(z.string()),
  GOOGLE_CLIENT_SECRET: optional(z.string()),

  // Optional: Stripe
  STRIPE_SECRET_KEY: optional(z.string()),
  STRIPE_WEBHOOK_SECRET: optional(z.string()),
  STRIPE_PRICE_ID: optional(z.string()),
  // Shown on /premium (USD per month). Must match the Stripe price; the price itself lives in Stripe.
  PLAN_PRICE_USD: z.preprocess(blank, z.coerce.number().positive().default(49)),

  // Optional: Resend
  RESEND_API_KEY: optional(z.string()),
  EMAIL_FROM: optional(z.string()),

  // Optional: AI Gateway (plain "provider/model" string)
  AI_GATEWAY_API_KEY: optional(z.string()),
  AI_MODEL: z.preprocess(blank, z.string().default("anthropic/claude-sonnet-4.5")),

  // Cron guard. Required to run crons in production; handlers fail closed.
  CRON_SECRET: optional(z.string()),

  // Free allowance of AI answers per month before the paywall.
  FREE_ANSWERS_PER_MONTH: z.preprocess(blank, z.coerce.number().int().min(0).default(3)),
});

const parsed = schema.safeParse(process.env);

if (!parsed.success) {
  const lines = parsed.error.issues.map((i) => `  - ${i.path.join(".")}: ${i.message}`);
  throw new Error(`Invalid environment, refusing to boot:\n${lines.join("\n")}`);
}

const e = parsed.data;

export const env = {
  ...e,
  isProd: e.NODE_ENV === "production",
  // Capability flags: a missing optional provider turns a feature off.
  has: {
    google: Boolean(e.GOOGLE_CLIENT_ID && e.GOOGLE_CLIENT_SECRET),
    stripe: Boolean(e.STRIPE_SECRET_KEY && e.STRIPE_WEBHOOK_SECRET && e.STRIPE_PRICE_ID),
    resend: Boolean(e.RESEND_API_KEY && e.EMAIL_FROM),
    ai: Boolean(e.AI_GATEWAY_API_KEY),
    cron: Boolean(e.CRON_SECRET),
  },
} as const;
