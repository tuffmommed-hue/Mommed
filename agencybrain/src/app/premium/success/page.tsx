import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { requireUser } from "@/lib/session";
import { ConfirmSubscription } from "./confirm";

export const metadata: Metadata = { title: "Confirming your subscription" };

export default async function SuccessPage({ searchParams }: { searchParams: Promise<{ session_id?: string }> }) {
  await requireUser();
  const { session_id } = await searchParams;
  if (!session_id) redirect("/premium");
  return (
    <main className="mx-auto grid w-full max-w-md flex-1 content-center gap-4 px-5 py-16">
      <ConfirmSubscription sessionId={session_id} />
    </main>
  );
}
