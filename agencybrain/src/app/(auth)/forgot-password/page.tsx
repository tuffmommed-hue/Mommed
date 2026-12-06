import type { Metadata } from "next";
import Link from "next/link";
import { ForgotForm } from "../forms";

export const metadata: Metadata = { title: "Reset your password" };

export default function ForgotPasswordPage() {
  return (
    <div className="grid gap-5">
      <h1 className="font-display text-4xl leading-none">Reset your password</h1>
      <p className="text-sm text-mute">Enter your email and we will send a link to choose a new password.</p>
      <ForgotForm />
      <Link href="/sign-in" className="text-sm text-mute hover:text-ink">
        Back to sign in
      </Link>
    </div>
  );
}
