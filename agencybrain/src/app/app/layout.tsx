import Link from "next/link";
import { Button } from "@/components/ui";
import { requireUser } from "@/lib/session";
import { signOutAction } from "./actions";

export default async function AppLayout({ children }: { children: React.ReactNode }) {
  const user = await requireUser();
  return (
    <>
      <header className="border-b border-line">
        <div className="mx-auto flex w-full max-w-5xl flex-wrap items-center gap-x-6 gap-y-2 px-5 py-3">
          <Link href="/app" className="mr-auto font-display text-2xl leading-none">
            AgencyBrain
          </Link>
          <Link href="/premium" className="text-sm text-mute hover:text-ink">
            Premium
          </Link>
          <span className="hidden text-sm text-mute sm:inline">{user.email}</span>
          <form action={signOutAction}>
            <Button type="submit" variant="ghost" className="min-h-9 px-3 text-sm">
              Sign out
            </Button>
          </form>
        </div>
      </header>
      {children}
    </>
  );
}
