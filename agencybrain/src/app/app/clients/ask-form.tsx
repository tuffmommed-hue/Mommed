"use client";

import { useActionState, useState } from "react";
import { useFormStatus } from "react-dom";
import { AnswerView } from "@/components/answer-view";
import { Button, Notice } from "@/components/ui";
import { askAction } from "../actions";

function AskButton() {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" disabled={pending} aria-busy={pending}>
      {pending ? "Searching…" : "Ask"}
    </Button>
  );
}

export function AskForm({ clientId, clientName }: { clientId: string; clientName: string }) {
  const [state, action] = useActionState(askAction, undefined);
  // Controlled on purpose: React resets uncontrolled fields when an action
  // finishes, which would overwrite text typed while an answer is pending.
  const [question, setQuestion] = useState("");
  return (
    <div className="grid gap-4">
      <form action={action} className="grid gap-3 sm:grid-cols-[minmax(0,1fr)_auto]">
        <input type="hidden" name="clientId" value={clientId} />
        <label htmlFor="question" className="sr-only">
          Ask about {clientName}
        </label>
        <input
          id="question"
          name="question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={`What did we promise ${clientName}? Where are the files? What is due?`}
          maxLength={500}
          autoComplete="off"
          required
          className="min-h-12 rounded-[10px] border border-line bg-bg px-3 text-base text-ink placeholder:text-mute focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        />
        <AskButton />
      </form>
      {state?.error ? <Notice tone="error">{state.error}</Notice> : null}
      {state?.result ? (
        <div aria-live="polite" className="motion-safe:animate-[fade-in_.25s_ease-out]">
          <AnswerView body={state.result} />
        </div>
      ) : null}
    </div>
  );
}
