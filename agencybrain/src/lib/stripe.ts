import Stripe from "stripe";
import { env } from "@/lib/env";

let client: Stripe | undefined;

// Throws if Stripe is not configured; callers check env.has.stripe first.
export function getStripe(): Stripe {
  if (!env.has.stripe || !env.STRIPE_SECRET_KEY) throw new Error("Stripe is not configured");
  client ??= new Stripe(env.STRIPE_SECRET_KEY);
  return client;
}
