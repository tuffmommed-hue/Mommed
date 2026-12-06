"use server";

import { redirect } from "next/navigation";
import { APIError } from "better-auth/api";
import { z } from "zod";
import { auth } from "@/lib/auth";
import { env } from "@/lib/env";

// `values` echoes non-secret input back after a failed submit: React resets
// uncontrolled fields after a Server Action, so without it a typo wipes the form.
export type FormState =
  | { error?: string; message?: string; values?: { name?: string; email?: string } }
  | undefined;

function echo(form: FormData) {
  const name = form.get("name");
  const email = form.get("email");
  return {
    name: typeof name === "string" ? name : undefined,
    email: typeof email === "string" ? email : undefined,
  };
}

const email = z.string().trim().toLowerCase().pipe(z.email("Enter a valid email address."));
const password = z.string().min(8, "Use at least 8 characters.").max(128);

function fail(e: unknown, form: FormData): FormState {
  const values = echo(form);
  if (e instanceof APIError) return { error: e.body?.message ?? "Something went wrong. Try again.", values };
  console.error("[auth]", e);
  return { error: "Something went wrong. Try again.", values };
}

function firstIssue(r: z.ZodSafeParseError<unknown>, form: FormData): FormState {
  return { error: r.error.issues[0]?.message ?? "Check the form and try again.", values: echo(form) };
}

export async function signUpAction(_: FormState, form: FormData): Promise<FormState> {
  const parsed = z
    .object({ name: z.string().trim().min(1, "Enter your name.").max(80), email, password })
    .safeParse(Object.fromEntries(form));
  if (!parsed.success) return firstIssue(parsed, form);
  try {
    await auth.api.signUpEmail({ body: parsed.data });
  } catch (e) {
    return fail(e, form);
  }
  redirect("/app");
}

export async function signInAction(_: FormState, form: FormData): Promise<FormState> {
  const parsed = z
    .object({ email, password: z.string().min(1, "Enter your password.") })
    .safeParse(Object.fromEntries(form));
  if (!parsed.success) return firstIssue(parsed, form);
  try {
    await auth.api.signInEmail({ body: parsed.data });
  } catch (e) {
    return fail(e, form);
  }
  redirect("/app");
}

export async function forgotPasswordAction(_: FormState, form: FormData): Promise<FormState> {
  const parsed = z.object({ email }).safeParse(Object.fromEntries(form));
  if (!parsed.success) return firstIssue(parsed, form);
  try {
    await auth.api.requestPasswordReset({
      body: { email: parsed.data.email, redirectTo: `${env.APP_URL}/reset-password` },
    });
  } catch (e) {
    console.error("[auth] reset request failed", e);
  }
  // Same answer whether or not the account exists.
  return { message: "If that email has an account, a reset link is on its way.", values: echo(form) };
}

export async function resetPasswordAction(_: FormState, form: FormData): Promise<FormState> {
  const parsed = z
    .object({ token: z.string().min(1, "This reset link is missing its token."), newPassword: password })
    .safeParse(Object.fromEntries(form));
  if (!parsed.success) return firstIssue(parsed, form);
  try {
    await auth.api.resetPassword({ body: parsed.data });
  } catch (e) {
    return fail(e, form);
  }
  redirect("/sign-in?reset=1");
}

export async function googleSignInAction(): Promise<void> {
  if (!env.has.google) redirect("/sign-in");
  const res = await auth.api.signInSocial({ body: { provider: "google", callbackURL: "/app" } });
  if (!res.url) redirect("/sign-in");
  redirect(res.url);
}
