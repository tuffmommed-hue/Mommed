"use client";

import { useActionState } from "react";
import { useFormStatus } from "react-dom";
import { Button, Field, Notice } from "@/components/ui";
import { createClientAction } from "./actions";

function Submit() {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" disabled={pending} aria-busy={pending}>
      {pending ? "Creating…" : "Create client"}
    </Button>
  );
}

export function NewClientForm() {
  const [state, action] = useActionState(createClientAction, undefined);
  return (
    <form action={action} className="grid gap-3">
      <Field label="Client name" name="name" placeholder="Northwind Coffee" maxLength={60} required />
      {state?.error ? <Notice tone="error">{state.error}</Notice> : null}
      <Submit />
    </form>
  );
}
