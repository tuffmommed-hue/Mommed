import { Prisma } from "@/generated/prisma/client";
import { db } from "@/lib/db";

// Retrieval is Postgres full-text search, always scoped to one client AND the
// signed-in user in the same query. The WHERE clause is the isolation check,
// not a filter applied afterwards.

const STOP = new Set(
  "a an and are as at be but by did do does for from had has have how i if in into is it its me my of on or our so than that the their them then there these they this to us was we were what when where which who whom why will with would you your about any".split(
    " ",
  ),
);

export function tokens(question: string): string[] {
  const seen = new Set<string>();
  for (const raw of question.toLowerCase().split(/[^a-z0-9]+/)) {
    if (raw.length >= 2 && !STOP.has(raw)) seen.add(raw);
    if (seen.size >= 12) break;
  }
  return [...seen];
}

export type Hit = {
  id: string;
  title: string;
  provider: string;
  url: string | null;
  body: string;
  rank: number;
};

export async function searchSources(userId: string, clientId: string, question: string): Promise<Hit[]> {
  const terms = tokens(question);
  if (terms.length === 0) return [];
  // Terms are [a-z0-9] only, so this string is safe to hand to to_tsquery.
  const tsq = terms.join(" | ");
  return db.$queryRaw<Hit[]>(Prisma.sql`
    SELECT s."id", s."title", s."provider"::text AS provider, s."url", s."body",
           ts_rank(to_tsvector('english', coalesce(s."title", '') || ' ' || s."body"), q.query)::float8 AS rank
    FROM "Source" s
    JOIN "Client" c ON c."id" = s."clientId"
    CROSS JOIN (SELECT to_tsquery('english', ${tsq}) AS query) q
    WHERE s."clientId" = ${clientId}
      AND c."userId" = ${userId}
      AND to_tsvector('english', coalesce(s."title", '') || ' ' || s."body") @@ q.query
    ORDER BY rank DESC
    LIMIT 5
  `);
}

export type Passage = { ref: string; hit: Hit; text: string };

// Cut each hit into paragraphs, score them by how many question terms they
// contain, and keep the best few within a character budget.
export function pickPassages(hits: Hit[], question: string, budget = 6000): Passage[] {
  const terms = tokens(question).map((t) => t.slice(0, Math.max(4, t.length - 2)));
  const scored: { score: number; order: number; passage: Passage }[] = [];
  hits.forEach((hit, i) => {
    const ref = `S${i + 1}`;
    const paras = hit.body
      .split(/\n{2,}|(?<=[.!?])\s+(?=[A-Z0-9])/)
      .map((p) => p.trim())
      .filter(Boolean)
      .map((p) => (p.length > 700 ? `${p.slice(0, 700)}…` : p));
    paras.forEach((text, j) => {
      const low = text.toLowerCase();
      const score = terms.filter((t) => low.includes(t)).length;
      if (score > 0) scored.push({ score: score * 10 - i, order: i * 1000 + j, passage: { ref, hit, text } });
    });
  });
  scored.sort((a, b) => b.score - a.score || a.order - b.order);
  const out: Passage[] = [];
  let used = 0;
  for (const s of scored) {
    if (out.length >= 8 || used + s.passage.text.length > budget) continue;
    out.push(s.passage);
    used += s.passage.text.length;
  }
  return out.sort((a, b) => a.ref.localeCompare(b.ref));
}
