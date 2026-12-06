"use client";

import { Button } from "@/components/ui";

export default function GlobalError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <main className="mx-auto grid w-full max-w-md flex-1 content-center gap-4 px-5 py-16">
      <h1 className="font-display text-4xl leading-none">Something went wrong</h1>
      <p className="text-mute">
        The page could not load. Try again; if it keeps happening, the problem is on our side.
        {error.digest ? (
          <>
            {" "}
            Reference <span className="num text-ink">{error.digest}</span>.
          </>
        ) : null}
      </p>
      <Button onClick={reset} className="w-fit">
        Try again
      </Button>
    </main>
  );
}
