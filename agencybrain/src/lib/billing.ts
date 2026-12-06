import type Stripe from "stripe";
import { db } from "@/lib/db";

// Access after a payment lapses: premiumUntil = period end + this window.
export const GRACE_DAYS = 3;
const DAY_MS = 86_400_000;

// Statuses that keep premium on. past_due stays on inside the grace window.
const ACTIVE = new Set(["active", "trialing", "past_due"]);

// Stripe moved the period end from the subscription onto its items.
export function periodEnd(sub: Stripe.Subscription): Date | null {
  const ends = sub.items.data.map((i) => i.current_period_end).filter((n): n is number => typeof n === "number");
  return ends.length ? new Date(Math.max(...ends) * 1000) : null;
}

export function premiumUntilFor(status: string, end: Date | null): Date | null {
  if (!ACTIVE.has(status) || !end) return null;
  return new Date(end.getTime() + GRACE_DAYS * DAY_MS);
}

export type SyncResult = { synced: boolean; reason?: "no-user" | "stale" | "superseded"; userId?: string };

// Mirror a Stripe subscription into our Subscription row and derive
// User.premiumUntil. Safe to call from the webhook and from the success
// redirect: it is idempotent and ignores events older than the newest applied.
export async function syncSubscription(sub: Stripe.Subscription, eventAt: Date): Promise<SyncResult> {
  const customerId = typeof sub.customer === "string" ? sub.customer : sub.customer.id;
  const byCustomer = await db.subscription.findUnique({ where: { stripeCustomerId: customerId } });
  const userId = sub.metadata?.userId || byCustomer?.userId;
  if (!userId) return { synced: false, reason: "no-user" };

  const existing = byCustomer ?? (await db.subscription.findUnique({ where: { userId } }));
  if (existing?.lastEventAt && eventAt < existing.lastEventAt) return { synced: false, reason: "stale", userId };
  // A late "canceled" for an old subscription must not switch off a newer live one.
  if (
    existing?.stripeSubscriptionId &&
    existing.stripeSubscriptionId !== sub.id &&
    ACTIVE.has(existing.status) &&
    !ACTIVE.has(sub.status)
  ) {
    return { synced: false, reason: "superseded", userId };
  }

  const end = periodEnd(sub);
  const data = {
    stripeCustomerId: customerId,
    stripeSubscriptionId: sub.id,
    status: sub.status,
    priceId: sub.items.data[0]?.price.id ?? null,
    currentPeriodEnd: end,
    cancelAtPeriodEnd: sub.cancel_at_period_end,
    lastEventAt: eventAt,
  };
  await db.$transaction([
    db.subscription.upsert({ where: { userId }, create: { userId, ...data }, update: data }),
    db.user.update({ where: { id: userId }, data: { premiumUntil: premiumUntilFor(sub.status, end) } }),
  ]);
  return { synced: true, userId };
}
