"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Button, Notice } from "@/components/ui";
import { syncCheckoutAction } from "../actions";

// Runs the sync Server Action once on arrival, so the buyer never waits on the
// webhook. If it fails, the webhook will still apply the subscription; the
// button lets them continue either way.
export function ConfirmSubscription({ sessionId }: { sessionId: string }) {
  const router = useRouter();
  const started = useRef(false);
  const [state, setState] = useState<"working" | "failed">("working");

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    syncCheckoutAction(sessionId).then((r) => {
      if (r.ok) router.replace("/premium?welcome=1");
      else setState("failed");
    });
  }, [sessionId, router]);

  if (state === "failed") {
    return (
      <>
        <h1 className="font-display text-4xl leading-none">Payment received</h1>
        <Notice tone="info">
          We could not confirm the subscription instantly. It will switch on within a minute once Stripe tells us.
        </Notice>
        <Button onClick={() => router.replace("/premium")}>Continue</Button>
      </>
    );
  }
  return (
    <>
      <h1 className="font-display text-4xl leading-none">Confirming your subscription…</h1>
      <p role="status" className="text-mute">
        This takes a few seconds.
      </p>
    </>
  );
}
