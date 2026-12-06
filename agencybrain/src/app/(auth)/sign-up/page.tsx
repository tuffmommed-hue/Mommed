import type { Metadata } from "next";
import Link from "next/link";
import { env } from "@/lib/env";
import { GoogleButton, SignUpForm } from "../forms";

export const metadata: Metadata = { title: "Create your account" };

export default function SignUpPage() {
  return (
    <div className="grid gap-5">
      <h1 className="font-display text-4xl leading-none">Create your account</h1>
      <p className="text-sm text-mute">Free to start. Add your first client and ask a question in two minutes.</p>
      {env.has.google ? (
        <>
          <GoogleButton />
          <p className="text-center text-sm text-mute">or with email</p>
        </>
      ) : null}
      <SignUpForm />
      <p className="text-sm text-mute">
        Already have an account?{" "}
        <Link href="/sign-in" className="text-ink underline underline-offset-4">
          Sign in
        </Link>
      </p>
    </div>
  );
}
