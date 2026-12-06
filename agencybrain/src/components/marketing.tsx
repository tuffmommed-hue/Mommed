import Link from "next/link";
import { GUIDES } from "@/lib/seo";

const focus = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

export function StartLink({ children = "Start free" }: { children?: string }) {
  return (
    <Link
      href="/sign-up"
      className={`inline-flex min-h-11 items-center justify-center rounded-[10px] bg-accent px-5 text-[15px] font-semibold text-accent-ink transition-[filter] hover:brightness-110 ${focus}`}
    >
      {children}
    </Link>
  );
}

export function SiteHeader() {
  return (
    <header className="border-b border-line">
      <div className="mx-auto flex w-full max-w-5xl flex-wrap items-center gap-x-6 gap-y-2 px-5 py-3">
        <Link href="/" className={`mr-auto font-display text-2xl leading-none ${focus}`}>
          AgencyBrain
        </Link>
        <Link href="/premium" className={`hidden text-sm text-mute hover:text-ink sm:inline ${focus}`}>
          Pricing
        </Link>
        <Link href="/sign-in" className={`text-sm text-mute hover:text-ink ${focus}`}>
          Sign in
        </Link>
        <StartLink />
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="mt-auto border-t border-line">
      <div className="mx-auto grid w-full max-w-5xl gap-8 px-5 py-10 sm:grid-cols-[1fr_auto]">
        <div className="grid content-start gap-2">
          <p className="font-display text-2xl leading-none">AgencyBrain</p>
          <p className="max-w-sm text-sm text-mute">
            Answers about one client at a time, from that client&apos;s own notes and files.
          </p>
        </div>
        <nav aria-label="Guides" className="grid content-start gap-2 text-sm">
          {GUIDES.map((g) => (
            <Link key={g.slug} href={`/guides/${g.slug}`} className={`text-mute hover:text-ink ${focus}`}>
              {g.metaTitle}
            </Link>
          ))}
          <Link href="/premium" className={`text-mute hover:text-ink ${focus}`}>
            Pricing
          </Link>
        </nav>
      </div>
    </footer>
  );
}
