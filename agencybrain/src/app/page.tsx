import Link from "next/link";
import { SiteFooter, SiteHeader, StartLink } from "@/components/marketing";
import { Tag } from "@/components/ui";
import { env } from "@/lib/env";
import { GUIDES } from "@/lib/seo";

const STEPS = [
  { h: "Add a client", p: "Each client is its own sealed workspace. Questions only ever search that client's sources." },
  { h: "Add what you know", p: "Paste notes, upload text files, or point to a Google Drive folder. Sources show up in the list as soon as they are indexed." },
  { h: "Ask", p: "Get promises, assets and deadlines in plain English. Every line links to the note or document it came from." },
];

const TODAY = [
  "Client workspaces, isolated from each other",
  "Pasted notes and uploaded text, Markdown, CSV, JSON and HTML files",
  "Google Drive folder sync (Docs, Sheets, Slides, text files), read-only",
  "Search and matching passages, free",
  "Cited AI answers: promises, assets, deadlines",
];
const NOT_YET = [
  "Slack, Notion, Figma and Gmail connectors",
  "PDF and image indexing",
  "Shared team workspaces and SSO",
  "Semantic search (search is keyword-based with stemming)",
];

export default function Home() {
  return (
    <>
      <SiteHeader />
      <main className="flex-1">
        <section className="mx-auto grid w-full max-w-5xl gap-10 px-5 py-14 lg:grid-cols-[minmax(0,1.05fr)_minmax(0,1fr)] lg:items-center lg:py-20">
          <div className="grid gap-6">
            <h1 className="font-display text-5xl leading-[1.02] sm:text-6xl">
              What did we promise this client, and where are the assets?
            </h1>
            <p className="max-w-xl text-lg text-mute">
              AgencyBrain answers from the notes and files you keep for each client, with the source next to every line.
              Built for agencies of 10 to 80 people juggling many client workspaces.
            </p>
            <div className="flex flex-wrap items-center gap-4">
              <StartLink />
              <span className="text-sm text-mute">Free to start. No sales call.</span>
            </div>
          </div>

          <figure className="grid gap-3" aria-label="Example answer">
            <div className="rounded-2xl border border-line bg-panel p-5 shadow-[0_1px_0_0_var(--line)]">
              <p className="text-sm text-mute">Northwind Coffee</p>
              <p className="mt-1 rounded-[10px] border border-line bg-bg px-3 py-2">What did we promise for the spring launch?</p>
              <ul className="mt-5 grid gap-4 border-l-2 border-accent pl-4">
                <li className="grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3">
                  <Tag kind="promise">promise</Tag>
                  <span className="grid gap-1">
                    <span>Three cut-downs for spring: one 15 second and two 6 second versions.</span>
                    <span className="text-[13px] text-mute">Kickoff call notes</span>
                  </span>
                </li>
                <li className="grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3">
                  <Tag kind="asset">asset</Tag>
                  <span className="grid gap-1">
                    <span>The approved logo pack is in Brand / Final as SVG and PNG.</span>
                    <span className="text-[13px] text-mute">Brand guidelines (Drive)</span>
                  </span>
                </li>
                <li className="grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3">
                  <Tag kind="deadline">deadline</Tag>
                  <span className="grid gap-1">
                    <span>
                      Social cut-downs go to the client for review on <span className="num">12 Dec</span>.
                    </span>
                    <span className="text-[13px] text-mute">Kickoff call notes</span>
                  </span>
                </li>
              </ul>
            </div>
            <figcaption className="text-[13px] text-mute">Example with sample data.</figcaption>
          </figure>
        </section>

        <section className="border-y border-line bg-panel">
          <div className="mx-auto grid w-full max-w-5xl gap-8 px-5 py-14 md:grid-cols-3">
            {STEPS.map((s) => (
              <div key={s.h} className="grid content-start gap-2">
                <h2 className="font-display text-3xl leading-none">{s.h}</h2>
                <p className="text-mute">{s.p}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="mx-auto grid w-full max-w-5xl gap-10 px-5 py-14 md:grid-cols-2">
          <div className="grid content-start gap-3">
            <h2 className="font-display text-4xl leading-none">Sealed by client</h2>
            <p className="text-mute">
              Every search is filtered by client and owner inside the database query, not hidden afterwards in the
              interface. A budget in one client&apos;s notes cannot show up in another client&apos;s answer.
            </p>
            <p className="text-mute">
              If the sources do not answer your question, you get no answer. A line without a source is never shown.
            </p>
          </div>
          <div className="grid gap-5">
            <div>
              <h3 className="mb-2 font-semibold">Works today</h3>
              <ul className="grid gap-1.5 text-mute">
                {TODAY.map((t) => (
                  <li key={t}>{t}</li>
                ))}
              </ul>
            </div>
            <div>
              <h3 className="mb-2 font-semibold">Not built yet</h3>
              <ul className="grid gap-1.5 text-mute">
                {NOT_YET.map((t) => (
                  <li key={t}>{t}</li>
                ))}
              </ul>
            </div>
          </div>
        </section>

        <section className="border-t border-line bg-panel">
          <div className="mx-auto grid w-full max-w-5xl gap-6 px-5 py-14 md:grid-cols-2">
            <div className="rounded-2xl border border-line bg-bg p-6">
              <h2 className="font-display text-3xl leading-none">Free</h2>
              <p className="num mt-3 text-4xl leading-none">$0</p>
              <ul className="mt-4 grid gap-1.5 text-mute">
                <li>Unlimited clients, sources and search</li>
                <li>
                  <span className="num">{env.FREE_ANSWERS_PER_MONTH}</span> cited AI answers a month
                </li>
                <li>One Google Drive folder</li>
              </ul>
            </div>
            <div className="rounded-2xl border border-accent bg-bg p-6">
              <h2 className="font-display text-3xl leading-none">Premium</h2>
              <p className="num mt-3 text-4xl leading-none">
                ${env.PLAN_PRICE_USD}
                <span className="text-lg text-mute"> / month</span>
              </p>
              <ul className="mt-4 grid gap-1.5 text-mute">
                <li>Unlimited cited AI answers</li>
                <li>Drive folders for every client</li>
                <li>Cancel any time in the billing portal</li>
              </ul>
            </div>
          </div>
          <div className="mx-auto flex w-full max-w-5xl flex-wrap items-center gap-4 px-5 pb-14">
            <StartLink />
            <Link href="/premium" className="text-sm text-mute underline underline-offset-4 hover:text-ink">
              Pricing details
            </Link>
          </div>
        </section>

        <section className="mx-auto w-full max-w-5xl px-5 py-14">
          <h2 className="font-display text-3xl leading-none">Guides</h2>
          <ul className="mt-4 grid gap-2">
            {GUIDES.map((g) => (
              <li key={g.slug}>
                <Link href={`/guides/${g.slug}`} className="underline underline-offset-4 hover:text-ink">
                  {g.metaTitle}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      </main>
      <SiteFooter />
    </>
  );
}
