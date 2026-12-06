import Link from "next/link";
import { redirectIfSignedIn } from "@/lib/session";

export default async function AuthLayout({ children }: { children: React.ReactNode }) {
  await redirectIfSignedIn();
  return (
    <main className="mx-auto grid w-full max-w-md flex-1 content-center gap-6 px-5 py-16">
      <Link href="/" className="font-display text-3xl leading-none">
        AgencyBrain
      </Link>
      <div className="rounded-2xl border border-line bg-panel p-6 sm:p-8">{children}</div>
    </main>
  );
}
