"use client";

import Link from "next/link";
import { useActionState } from "react";
import { useFormStatus } from "react-dom";
import { Button, Field, Notice } from "@/components/ui";
import {
  forgotPasswordAction,
  googleSignInAction,
  resetPasswordAction,
  signInAction,
  signUpAction,
  type FormState,
} from "./actions";

function Submit({ children }: { children: string }) {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" disabled={pending} aria-busy={pending}>
      {pending ? "Working…" : children}
    </Button>
  );
}

function Status({ state }: { state: FormState }) {
  if (state?.error) return <Notice tone="error">{state.error}</Notice>;
  if (state?.message) return <Notice tone="info">{state.message}</Notice>;
  return null;
}

export function GoogleButton() {
  return (
    <form action={googleSignInAction}>
      <Button type="submit" variant="ghost" className="w-full">
        Continue with Google
      </Button>
    </form>
  );
}

export function SignInForm({ justReset }: { justReset: boolean }) {
  const [state, action] = useActionState(signInAction, undefined);
  return (
    <form action={action} className="grid gap-4">
      {justReset ? <Notice tone="info">Password updated. Sign in with the new one.</Notice> : null}
      <Field label="Email" name="email" type="email" autoComplete="email" defaultValue={state?.values?.email} required />
      <Field label="Password" name="password" type="password" autoComplete="current-password" required />
      <Status state={state} />
      <Submit>Sign in</Submit>
      <Link href="/forgot-password" className="text-sm text-mute hover:text-ink">
        Forgot your password?
      </Link>
    </form>
  );
}

export function SignUpForm() {
  const [state, action] = useActionState(signUpAction, undefined);
  return (
    <form action={action} className="grid gap-4">
      <Field label="Your name" name="name" autoComplete="name" defaultValue={state?.values?.name} required />
      <Field label="Work email" name="email" type="email" autoComplete="email" defaultValue={state?.values?.email} required />
      <Field
        label="Password"
        name="password"
        type="password"
        autoComplete="new-password"
        minLength={8}
        hint="At least 8 characters."
        required
      />
      <Status state={state} />
      <Submit>Create account</Submit>
    </form>
  );
}

export function ForgotForm() {
  const [state, action] = useActionState(forgotPasswordAction, undefined);
  return (
    <form action={action} className="grid gap-4">
      <Field label="Email" name="email" type="email" autoComplete="email" defaultValue={state?.values?.email} required />
      <Status state={state} />
      <Submit>Send reset link</Submit>
    </form>
  );
}

export function ResetForm({ token }: { token: string }) {
  const [state, action] = useActionState(resetPasswordAction, undefined);
  return (
    <form action={action} className="grid gap-4">
      <input type="hidden" name="token" value={token} />
      <Field
        label="New password"
        name="newPassword"
        type="password"
        autoComplete="new-password"
        minLength={8}
        hint="At least 8 characters."
        required
      />
      <Status state={state} />
      <Submit>Set new password</Submit>
    </form>
  );
}
