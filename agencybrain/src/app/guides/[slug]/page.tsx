import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { SiteFooter, SiteHeader, StartLink } from "@/components/marketing";
import { GUIDES, guideBySlug } from "@/lib/seo";

export function generateStaticParams() {
  return GUIDES.map((g) => ({ slug: g.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const g = guideBySlug(slug);
  if (!g) return {};
  const path = `/guides/${g.slug}`;
  return {
    title: g.metaTitle,
    description: g.description,
    alternates: { canonical: path },
    openGraph: { title: g.metaTitle, description: g.description, url: path, type: "article" },
  };
}

export default async function GuidePage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const g = guideBySlug(slug);
  if (!g) notFound();

  const faqLd = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: g.faq.map((f) => ({
      "@type": "Question",
      name: f.q,
      acceptedAnswer: { "@type": "Answer", text: f.a },
    })),
  };

  return (
    <>
      <SiteHeader />
      <main className="mx-auto w-full max-w-3xl flex-1 px-5 py-14">
        <h1 className="font-display text-4xl leading-[1.05] sm:text-5xl">{g.h1}</h1>
        <p className="mt-5 text-lg text-mute">{g.intro}</p>
        <div className="mt-6">
          <StartLink />
        </div>

        {g.sections.map((s) => (
          <section key={s.h} className="mt-12">
            <h2 className="font-display text-3xl leading-tight">{s.h}</h2>
            <div className="mt-3 grid gap-3 text-[17px] leading-relaxed text-mute">
              {s.body.map((p) => (
                <p key={p}>{p}</p>
              ))}
            </div>
          </section>
        ))}

        <section className="mt-14">
          <h2 className="font-display text-3xl leading-tight">Questions</h2>
          <div className="mt-4 grid gap-2">
            {g.faq.map((f) => (
              <details key={f.q} className="rounded-xl border border-line bg-panel px-4 py-3">
                <summary className="cursor-pointer font-medium">{f.q}</summary>
                <p className="mt-2 text-mute">{f.a}</p>
              </details>
            ))}
          </div>
        </section>

        <section className="mt-14 rounded-2xl border border-line bg-panel p-6">
          <h2 className="font-display text-3xl leading-tight">Try it on one client</h2>
          <p className="mt-2 text-mute">Free to start. Add a client, add a document and ask a question in about two minutes.</p>
          <div className="mt-4 flex flex-wrap items-center gap-4">
            <StartLink />
            <Link href="/premium" className="text-sm text-mute underline underline-offset-4 hover:text-ink">
              See pricing
            </Link>
          </div>
        </section>

        <nav aria-label="Related guides" className="mt-12 grid gap-1 text-sm">
          <p className="text-mute">More guides</p>
          {GUIDES.filter((x) => x.slug !== g.slug).map((x) => (
            <Link key={x.slug} href={`/guides/${x.slug}`} className="w-fit underline underline-offset-4 hover:text-ink">
              {x.metaTitle}
            </Link>
          ))}
        </nav>
      </main>
      <SiteFooter />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(faqLd).replace(/</g, "\\u003c") }}
      />
    </>
  );
}
