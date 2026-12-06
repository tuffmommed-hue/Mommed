import type { Metadata } from "next";
import Link from "next/link";
import { Button, Card, Notice } from "@/components/ui";
import { db } from "@/lib/db";
import { env } from "@/lib/env";
import { getEntitlement } from "@/lib/entitlement";
import { getSession } from "@/lib/session";
import { openPortalAction, startCheckoutAction } from "./actions";

export const metadata: Metadata = { title: "Premium" };

const ERRORS: Record<string, string> = {
  "not-configured": "Billing is not switched on for this server yet.",
  already: "You already have an active subscription. Use manage billing to change it.",
  canceled: "Checkout was canceled. You were not charged.",
  checkout: "We could not start checkout. Try again in a moment.",
  portal: "We could not open the billing portal. Try again in a moment.",
  "no-customer": "There is no billing account for you yet.",
};

const fmt = (d: Date) => d.toISOString().slice(0, 10);

export default async function PremiumPage({
  searchParams,
}: {
  searchParams: Promise<{ error?: string; welcome?: string }>;
}) {
  const { error, welcome } = await searchParams;
  const session = await getSession();
  const user = session?.user;
  const [ent, sub] = user
    ? await Promise.all([getEntitlement(user.id), db.subscription.findUnique({ where: { userId: user.id } })])
    : [null, null];

  return (
    <>
      <header className="border-b border-line">
        <div className="mx-auto flex w-full max-w-5xl items-center gap-6 px-5 py-3">
          <Link href="/" className="mr-auto font-display text-2xl leading-none">
            AgencyBrain
          </Link>
          {user ? (
            <Link href="/app" className="text-sm text-mute hover:text-ink">
              Dashboard
            </Link>
          ) : (
            <Link href="/sign-in" className="text-sm text-mute hover:text-ink">
              Sign in
            </Link>
          )}
        </div>
      </header>

      <main className="mx-auto w-full max-w-5xl flex-1 px-5 py-14">
        <h1 className="font-display text-5xl leading-none">One plan. Every client.</h1>
        <p className="mt-4 max-w-xl text-mute">
          Searching your sources and reading the matching passages is free. Premium adds cited answers that sort what you
          promised, where the assets are and what is due.
        </p>

        <div className="mt-8 grid max-w-xl gap-3">
          {welcome ? <Notice tone="info">You are subscribed. Cited answers are now unlimited.</Notice> : null}
          {error && ERRORS[error] ? <Notice tone="error">{ERRORS[error]}</Notice> : null}
        </div>

        <Card className="mt-6 max-w-xl">
          <p className="num text-6xl leading-none">
            ${env.PLAN_PRICE_USD}
            <span className="text-xl text-mute"> / month</span>
          </p>
          <ul className="mt-6 grid gap-2 text-mute">
            <li>Unlimited cited AI answers (free plan: {env.FREE_ANSWERS_PER_MONTH} a month)</li>
            <li>Every client stays in its own sealed workspace</li>
            <li>Card, invoices and cancellation in the billing portal</li>
          </ul>

          <div className="mt-8 grid gap-3">
            {!user ? (
              <Link
                href="/sign-up"
                className="inline-flex min-h-11 items-center justify-center rounded-[10px] bg-accent px-5 text-[15px] font-semibold text-accent-ink hover:brightness-110 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
              >
                Create a free account first
              </Link>
            ) : ent?.premium ? (
              <>
                <p className="text-sm text-mute">
                  Premium is active
                  {sub?.currentPeriodEnd ? (
                    <>
                      {sub.cancelAtPeriodEnd ? ", ends " : ", renews "}
                      <span className="num text-ink">{fmt(sub.currentPeriodEnd)}</span>
                    </>
                  ) : null}
                  .
                </p>
                <form action={openPortalAction}>
                  <Button type="submit" variant="ghost" className="w-full">
                    Manage billing
                  </Button>
                </form>
              </>
            ) : (
              <>
                <form action={startCheckoutAction}>
                  <Button type="submit" className="w-full" disabled={!env.has.stripe}>
                    Subscribe
                  </Button>
                </form>
                {!env.has.stripe ? <p className="text-sm text-mute">{ERRORS["not-configured"]}</p> : null}
                {sub?.stripeCustomerId ? (
                  <form action={openPortalAction}>
                    <Button type="submit" variant="ghost" className="w-full" disabled={!env.has.stripe}>
                      Manage billing
                    </Button>
                  </form>
                ) : null}
              </>
            )}
          </div>
        </Card>
      </main>
    </>
  );
}
