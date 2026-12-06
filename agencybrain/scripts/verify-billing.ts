// Regression checks for subscription mirroring (no Stripe account needed: uses fabricated subscription objects).
// Run: npm run verify:billing  (needs DATABASE_URL). Creates throwaway users and deletes them at the end.
import type Stripe from "stripe";
import { db } from "@/lib/db";
import { GRACE_DAYS, periodEnd, premiumUntilFor, syncSubscription } from "@/lib/billing";

const res: string[] = [];
const check = (n: string, c: boolean) => res.push(`${c ? "PASS" : "FAIL"} ${n}`);
const tag = `b${Date.now()}`;
const DAY = 86_400_000;

type S = { id: string; customer: string; status: string; end: number | number[]; userId?: string; cancel?: boolean };
const sub = (o: S) =>
  ({
    id: o.id,
    customer: o.customer,
    status: o.status,
    cancel_at_period_end: !!o.cancel,
    metadata: o.userId ? { userId: o.userId } : {},
    items: { data: [o.end].flat().map((e) => ({ current_period_end: e, price: { id: "price_x" } })) },
  }) as unknown as Stripe.Subscription;

async function main() {
  const u = await db.user.create({ data: { id: `${tag}-u`, name: "B", email: `${tag}-u@t.dev` } });
  const u2 = await db.user.create({ data: { id: `${tag}-v`, name: "V", email: `${tag}-v@t.dev` } });
  const endSec = Math.floor((Date.now() + 30 * DAY) / 1000);
  const t0 = new Date(Date.now() - 60_000);
  const premiumOf = async (id: string) => (await db.user.findUniqueOrThrow({ where: { id } })).premiumUntil;

  check("periodEnd takes the latest item end", periodEnd(sub({ id: "x", customer: "c", status: "active", end: [100, 300, 200] }))?.getTime() === 300_000);
  check("premiumUntil = end + grace for active", premiumUntilFor("active", new Date(1000))?.getTime() === 1000 + GRACE_DAYS * DAY);
  check("canceled has no premium", premiumUntilFor("canceled", new Date(1000)) === null);
  check("incomplete has no premium", premiumUntilFor("incomplete", new Date(1000)) === null);

  const r1 = await syncSubscription(sub({ id: "sub_1", customer: `cus_${tag}`, status: "active", end: endSec, userId: u.id }), t0);
  check("active subscription syncs", r1.synced && r1.userId === u.id);
  check("premiumUntil is period end + grace", (await premiumOf(u.id))?.getTime() === endSec * 1000 + GRACE_DAYS * DAY);
  const row = await db.subscription.findUniqueOrThrow({ where: { userId: u.id } });
  check("row mirrors status, customer and price", row.status === "active" && row.stripeCustomerId === `cus_${tag}` && row.priceId === "price_x");

  const stale = await syncSubscription(sub({ id: "sub_1", customer: `cus_${tag}`, status: "canceled", end: endSec, userId: u.id }), new Date(t0.getTime() - 5000));
  check("older event is ignored", !stale.synced && stale.reason === "stale" && (await premiumOf(u.id)) !== null);

  const pd = await syncSubscription(sub({ id: "sub_1", customer: `cus_${tag}`, status: "past_due", end: endSec, userId: u.id }), new Date(t0.getTime() + 1000));
  check("past_due keeps premium inside grace", pd.synced && (await premiumOf(u.id)) !== null);

  const ca = await syncSubscription(sub({ id: "sub_1", customer: `cus_${tag}`, status: "active", end: endSec, userId: u.id, cancel: true }), new Date(t0.getTime() + 2000));
  check("cancel-at-period-end is mirrored and still premium", ca.synced && (await db.subscription.findUniqueOrThrow({ where: { userId: u.id } })).cancelAtPeriodEnd && (await premiumOf(u.id)) !== null);

  // customer lookup when metadata is missing
  const byCus = await syncSubscription(sub({ id: "sub_1", customer: `cus_${tag}`, status: "active", end: endSec + 86400 }), new Date(t0.getTime() + 3000));
  check("finds the user by customer id when metadata is absent", byCus.synced && byCus.userId === u.id);
  const none = await syncSubscription(sub({ id: "sub_z", customer: "cus_unknown", status: "active", end: endSec }), new Date());
  check("unknown customer without metadata is not applied", !none.synced && none.reason === "no-user");

  // superseded: new live subscription, then a late cancel of the old one
  await syncSubscription(sub({ id: "sub_new", customer: `cus_${tag}`, status: "active", end: endSec, userId: u.id }), new Date(t0.getTime() + 4000));
  const late = await syncSubscription(sub({ id: "sub_old", customer: `cus_${tag}`, status: "canceled", end: endSec, userId: u.id }), new Date(t0.getTime() + 5000));
  check("late cancel of an old subscription does not switch off the new one", !late.synced && late.reason === "superseded" && (await premiumOf(u.id)) !== null);

  const del = await syncSubscription(sub({ id: "sub_new", customer: `cus_${tag}`, status: "canceled", end: endSec, userId: u.id }), new Date(t0.getTime() + 6000));
  check("canceling the live subscription clears premiumUntil", del.synced && (await premiumOf(u.id)) === null);

  // another user is untouched
  check("other users are not affected", (await premiumOf(u2.id)) === null);

  await db.user.deleteMany({ where: { id: { in: [u.id, u2.id] } } });
  check("deleting a user cascades the subscription row", (await db.subscription.count({ where: { stripeCustomerId: `cus_${tag}` } })) === 0);
}
main().then(() => { console.log(res.join("\n")); process.exit(res.some((r) => r.startsWith("FAIL")) ? 1 : 0); })
  .catch((e) => { console.log(res.join("\n")); console.error("CRASH", e); process.exit(1); });
