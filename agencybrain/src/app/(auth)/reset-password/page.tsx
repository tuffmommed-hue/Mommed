import type { Metadata } from "next";
import Link from "next/link";
import { Notice } from "@/components/ui";
import { ResetForm } from "../forms";

export const metadata: Metadata = { title: "Choose a new password" };

export default async function ResetPasswordPage({
  searchParams,
}: {
  searchParams: Promise<{ token?: string; error?: string }>;
}) {
  const { token, error } = await searchParams;
  return (
    <div className="grid gap-5">
      <h1 className="font-display text-4xl leading-none">Choose a new password</h1>
      {token && !error ? (
        <ResetForm token={token} />
      ) : (
        <>
          <Notice tone="error">This reset link is invalid or has expired.</Notice>
          <Link href="/forgot-password" className="text-sm text-ink underline underline-offset-4">
            Request a new link
          </Link>
        </>
      )}
    </div>
  );
}
