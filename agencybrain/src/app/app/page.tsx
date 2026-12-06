import type { Metadata } from "next";
import Link from "next/link";
import { Card, Meter } from "@/components/ui";
import { db } from "@/lib/db";
import { swatch } from "@/lib/clients";
import { getEntitlement } from "@/lib/entitlement";
import { requireUser } from "@/lib/session";
import { NewClientForm } from "./new-client-form";

export const metadata: Metadata = { title: "Dashboard" };

export default async function Dashboard() {
  const user = await requireUser();
  const [clients, answerCount, ent] = await Promise.all([
    db.client.findMany({
      where: { userId: user.id },
      orderBy: { createdAt: "asc" },
      include: { _count: { select: { sources: true, answers: true } } },
    }),
    db.answer.count({ where: { userId: user.id } }),
    getEntitlement(user.id),
  ]);

  if (clients.length === 0) {
    return (
      <main className="mx-auto w-full max-w-2xl flex-1 px-5 py-14">
        <p className="num text-sm text-mute">Step 1 of 3</p>
        <h1 className="mt-2 font-display text-5xl leading-none">Add your first client</h1>
        <p className="mt-4 text-mute">
          Each client gets its own sealed workspace. Next you add a document, then ask a question and see the answer
          with its source.
        </p>
        <Card className="mt-8">
          <NewClientForm />
        </Card>
      </main>
    );
  }

  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-5 py-10">
      <h1 className="font-display text-4xl leading-none">Welcome back, {user.name.split(" ")[0]}</h1>

      <div className="mt-8 grid gap-4 sm:grid-cols-2">
        <Card>
          <p className="text-sm text-mute">Cited answers produced</p>
          <p className="num mt-2 text-5xl leading-none">{answerCount}</p>
        </Card>
        <Card>
          <p className="text-sm text-mute">AI answers this month</p>
          {ent.premium ? (
            <>
              <p className="num mt-2 text-5xl leading-none">{ent.used}</p>
              <p className="mt-3 text-sm text-mute">Premium: no monthly limit.</p>
            </>
          ) : (
            <>
              <p className="num mt-2 text-5xl leading-none">
                {ent.used}
                <span className="text-2xl text-mute"> / {ent.freeLimit}</span>
              </p>
              <div className="mt-3">
                <Meter value={ent.used} max={ent.freeLimit} label="Free AI answers used this month" />
              </div>
            </>
          )}
        </Card>
      </div>

      <h2 className="mt-12 font-display text-3xl leading-none">Clients</h2>
      <ul className="mt-5 grid gap-3 sm:grid-cols-2">
        {clients.map((c) => (
          <li key={c.id}>
            <Link
              href={`/app/clients/${c.id}`}
              className="flex items-center gap-4 rounded-2xl border border-line bg-panel p-5 transition-colors hover:bg-panel-2 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
            >
              <span aria-hidden className="size-3 flex-none rounded-[4px]" style={{ background: swatch(c.hue) }} />
              <span className="grid gap-0.5">
                <span className="font-semibold">{c.name}</span>
                <span className="num text-[13px] text-mute">
                  {c._count.sources} sources · {c._count.answers} answers
                </span>
              </span>
            </Link>
          </li>
        ))}
      </ul>

      <Card className="mt-6 max-w-md">
        <h3 className="mb-3 font-semibold">Add another client</h3>
        <NewClientForm />
      </Card>
    </main>
  );
}
