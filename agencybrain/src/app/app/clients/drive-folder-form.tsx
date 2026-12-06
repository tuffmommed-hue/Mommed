"use client";

import { useActionState } from "react";
import { useFormStatus } from "react-dom";
import { Button, Field, Notice } from "@/components/ui";
import { setDriveFolderAction } from "../actions";

function Submit() {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" disabled={pending} aria-busy={pending}>
      {pending ? "Syncing…" : "Connect folder"}
    </Button>
  );
}

export function DriveFolderForm({ clientId }: { clientId: string }) {
  const [state, action] = useActionState(setDriveFolderAction, undefined);
  return (
    <form action={action} className="grid gap-3">
      <input type="hidden" name="clientId" value={clientId} />
      <Field
        label="Drive folder link"
        name="folder"
        placeholder="https://drive.google.com/drive/folders/…"
        hint="Docs, Sheets, Slides and text files in the folder are indexed. Subfolders are not."
        required
      />
      {state?.error ? <Notice tone="error">{state.error}</Notice> : null}
      {state?.ok ? <Notice tone="info">{state.ok}</Notice> : null}
      <Submit />
    </form>
  );
}
