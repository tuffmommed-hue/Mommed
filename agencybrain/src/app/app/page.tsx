import type { Metadata } from "next";
import { Button, Card } from "@/components/ui";
import { requireUser } from "@/lib/session";
import { signOutAction } from "./actions";

export const metadata: Metadata = { title: "Dashboard" };

export default async function AppHome() {
  const user = await requireUser();
  return (
    <main className="mx-auto w-full max-w-4xl flex-1 px-5 py-12">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="font-display text-4xl leading-none">Welcome, {user.name}</h1>
        <form action={signOutAction}>
          <Button type="submit" variant="ghost">
            Sign out
          </Button>
        </form>
      </div>
      <Card className="mt-8">
        <p className="text-mute">
          Signed in as <span className="text-ink">{user.email}</span>. Clients and sources arrive in the next step.
        </p>
      </Card>
    </main>
  );
}
