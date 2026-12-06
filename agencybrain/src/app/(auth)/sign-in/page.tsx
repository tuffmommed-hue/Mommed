import type { Metadata } from "next";
import Link from "next/link";
import { env } from "@/lib/env";
import { GoogleButton, SignInForm } from "../forms";

export const metadata: Metadata = { title: "Sign in" };

export default async function SignInPage({ searchParams }: { searchParams: Promise<{ reset?: string }> }) {
  const { reset } = await searchParams;
  return (
    <div className="grid gap-5">
      <h1 className="font-display text-4xl leading-none">Sign in</h1>
      {env.has.google ? (
        <>
          <GoogleButton />
          <p className="text-center text-sm text-mute">or with email</p>
        </>
      ) : null}
      <SignInForm justReset={reset === "1"} />
      <p className="text-sm text-mute">
        New here?{" "}
        <Link href="/sign-up" className="text-ink underline underline-offset-4">
          Create an account
        </Link>
      </p>
    </div>
  );
}
