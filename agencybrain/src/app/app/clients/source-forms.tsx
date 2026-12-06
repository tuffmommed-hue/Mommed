"use client";

import { useActionState, useRef } from "react";
import { useFormStatus } from "react-dom";
import { Button, Field, Notice } from "@/components/ui";
import { addPasteSourceAction, addUploadSourceAction, type ActionState } from "../actions";

function Submit({ children }: { children: string }) {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" variant="ghost" disabled={pending} aria-busy={pending}>
      {pending ? "Adding…" : children}
    </Button>
  );
}

function Result({ state }: { state: ActionState }) {
  if (state?.error) return <Notice tone="error">{state.error}</Notice>;
  if (state?.ok) return <Notice tone="info">{state.ok}</Notice>;
  return null;
}

export function PasteForm({ clientId }: { clientId: string }) {
  const [state, action] = useActionState(addPasteSourceAction, undefined);
  const ref = useRef<HTMLFormElement>(null);
  return (
    <form ref={ref} action={action} className="grid gap-3">
      <input type="hidden" name="clientId" value={clientId} />
      <Field label="Title" name="title" placeholder="Kickoff call notes" maxLength={120} required />
      <div className="grid gap-1.5">
        <label htmlFor="paste-body" className="text-sm font-medium">
          Text
        </label>
        <textarea
          id="paste-body"
          name="body"
          rows={6}
          required
          maxLength={100000}
          placeholder="Paste a brief, email thread, Slack export or meeting notes."
          className="rounded-[10px] border border-line bg-bg px-3 py-2 text-base text-ink placeholder:text-mute focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        />
      </div>
      <Result state={state} />
      <Submit>Add note</Submit>
    </form>
  );
}

export function UploadForm({ clientId }: { clientId: string }) {
  const [state, action] = useActionState(addUploadSourceAction, undefined);
  return (
    <form action={action} className="grid gap-3">
      <input type="hidden" name="clientId" value={clientId} />
      <Field
        label="File"
        name="file"
        type="file"
        accept=".txt,.md,.markdown,.csv,.json,.html,.htm,text/*"
        hint="Plain text files up to 200 KB: .txt, .md, .csv, .json, .html."
        required
      />
      <Result state={state} />
      <Submit>Upload file</Submit>
    </form>
  );
}
