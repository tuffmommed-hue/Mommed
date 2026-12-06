import { db } from "@/lib/db";
import { env } from "@/lib/env";

// One field decides premium access: User.premiumUntil (written by the Stripe
// webhook). Free users get a small monthly allowance of AI answers.

export const currentMonth = () => new Date().toISOString().slice(0, 7);

export async function getEntitlement(userId: string) {
  const month = currentMonth();
  const [user, meter] = await Promise.all([
    db.user.findUnique({ where: { id: userId }, select: { premiumUntil: true } }),
    db.usageMeter.findUnique({ where: { userId_month: { userId, month } } }),
  ]);
  const premium = Boolean(user?.premiumUntil && user.premiumUntil.getTime() > Date.now());
  const used = meter?.questions ?? 0;
  const freeLimit = env.FREE_ANSWERS_PER_MONTH;
  return { premium, used, freeLimit, canAsk: premium || used < freeLimit };
}

// Reserve one AI answer before spending money on it. The conditional update
// makes the free limit hold even when two requests race.
export async function reserveAnswer(userId: string, premium: boolean): Promise<boolean> {
  const month = currentMonth();
  // INSERT ... ON CONFLICT DO NOTHING: two first-of-the-month requests at once
  // must not collide on the unique (userId, month) row.
  await db.usageMeter.createMany({ data: [{ userId, month, questions: 0 }], skipDuplicates: true });
  if (premium) {
    await db.usageMeter.update({
      where: { userId_month: { userId, month } },
      data: { questions: { increment: 1 } },
    });
    return true;
  }
  const { count } = await db.usageMeter.updateMany({
    where: { userId, month, questions: { lt: env.FREE_ANSWERS_PER_MONTH } },
    data: { questions: { increment: 1 } },
  });
  return count === 1;
}

export async function refundAnswer(userId: string): Promise<void> {
  await db.usageMeter.updateMany({
    where: { userId, month: currentMonth(), questions: { gt: 0 } },
    data: { questions: { decrement: 1 } },
  });
}
