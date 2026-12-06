"use server";

import { redirect } from "next/navigation";
import type Stripe from "stripe";
import { syncSubscription } from "@/lib/billing";
import { db } from "@/lib/db";
import { env } from "@/lib/env";
import { getEntitlement } from "@/lib/entitlement";
import { requireUser } from "@/lib/session";
import { getStripe } from "@/lib/stripe";

// Both actions end in a redirect to Stripe. Failures send the user back to
// /premium with a short code the page turns into a message.

export async function startCheckoutAction(): Promise<void> {
  const user = await requireUser();
  if (!env.has.stripe || !env.STRIPE_PRICE_ID) redirect("/premium?error=not-configured");
  if ((await getEntitlement(user.id)).premium) redirect("/premium?error=already");

  let url: string | null = null;
  try {
    const stripe = getStripe();
    // Reuse the Stripe customer if this user ever had one.
    const row = await db.subscription.findUnique({ where: { userId: user.id } });
    let customerId = row?.stripeCustomerId;
    if (!customerId) {
      const customer = await stripe.customers.create({
        email: user.email,
        name: user.name,
        metadata: { userId: user.id },
      });
      customerId = customer.id;
      await db.subscription.upsert({
        where: { userId: user.id },
        create: { userId: user.id, stripeCustomerId: customerId },
        update: {},
      });
    }
    const session = await stripe.checkout.sessions.create({
      mode: "subscription",
      customer: customerId,
      client_reference_id: user.id,
      line_items: [{ price: env.STRIPE_PRICE_ID, quantity: 1 }],
      subscription_data: { metadata: { userId: user.id } },
      success_url: `${env.APP_URL}/premium/success?session_id={CHECKOUT_SESSION_ID}`,
      cancel_url: `${env.APP_URL}/premium?error=canceled`,
    });
    url = session.url;
  } catch (e) {
    console.error("[billing] checkout failed", e);
  }
  redirect(url ?? "/premium?error=checkout");
}

export async function openPortalAction(): Promise<void> {
  const user = await requireUser();
  if (!env.has.stripe) redirect("/premium?error=not-configured");
  const row = await db.subscription.findUnique({ where: { userId: user.id } });
  if (!row) redirect("/premium?error=no-customer");

  let url: string | null = null;
  try {
    const session = await getStripe().billingPortal.sessions.create({
      customer: row.stripeCustomerId,
      return_url: `${env.APP_URL}/premium`,
    });
    url = session.url;
  } catch (e) {
    console.error("[billing] portal failed", e);
  }
  redirect(url ?? "/premium?error=portal");
}

// Called from the success page so the buyer is premium before the webhook lands.
export async function syncCheckoutAction(sessionId: string): Promise<{ ok: boolean }> {
  const user = await requireUser();
  if (!env.has.stripe || !/^cs_[A-Za-z0-9_]+$/.test(sessionId)) return { ok: false };
  try {
    const session = await getStripe().checkout.sessions.retrieve(sessionId, { expand: ["subscription"] });
    // Only the user who started this checkout can claim it.
    if (session.client_reference_id !== user.id) return { ok: false };
    const sub = session.subscription as Stripe.Subscription | null;
    if (!sub || typeof sub === "string") return { ok: false };
    const result = await syncSubscription(sub, new Date());
    return { ok: result.synced || result.reason === "stale" };
  } catch (e) {
    console.error("[billing] success sync failed", e);
    return { ok: false };
  }
}
