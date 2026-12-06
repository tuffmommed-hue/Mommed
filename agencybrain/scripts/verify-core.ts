// Regression checks against a real database (set DATABASE_URL, e.g. a local or Neon dev branch).
// Run: npm run verify:core. Creates throwaway users and deletes them at the end.
import { MockLanguageModelV4 } from "ai/test";
import { db } from "@/lib/db";
import { searchSources, pickPassages, tokens } from "@/lib/retrieval";
import { aiAnswer } from "@/lib/answer";
import { getEntitlement, reserveAnswer, refundAnswer } from "@/lib/entitlement";

const res: string[] = [];
const check = (n: string, c: boolean) => res.push(`${c ? "PASS" : "FAIL"} ${n}`);
const tag = `t${Date.now()}`;

async function main() {
  const [ua, ub] = await Promise.all(
    ["a", "b"].map((x) => db.user.create({ data: { id: `${tag}-${x}`, name: x, email: `${tag}-${x}@t.dev` } })),
  );
  const ca = await db.client.create({ data: { userId: ua.id, name: "Alpha" } });
  const cb = await db.client.create({ data: { userId: ua.id, name: "Bravo" } });
  const cu = await db.client.create({ data: { userId: ub.id, name: "Other user's" } });
  await db.source.create({ data: { clientId: ca.id, provider: "paste", title: "Alpha kickoff", body: "We promised three cut-downs for the spring launch.\n\nLogos are in Brand / Final." } });
  await db.source.create({ data: { clientId: cb.id, provider: "paste", title: "Bravo budget", body: "Bravo confidential budget is ninety thousand. Spring launch moved to May." } });
  await db.source.create({ data: { clientId: cu.id, provider: "paste", title: "Other budget", body: "Other user's secret spring launch budget." } });

  // isolation
  const own = await searchSources(ua.id, ca.id, "spring launch promised");
  check("finds own client's source", own.length === 1 && own[0].title === "Alpha kickoff");
  check("same user, other client's text never appears", !own.some((h) => h.body.includes("confidential")));
  check("budget query in Alpha returns nothing from Bravo", (await searchSources(ua.id, ca.id, "budget")).length === 0);
  check("other user cannot search my client", (await searchSources(ub.id, ca.id, "spring launch")).length === 0);
  check("I cannot search another user's client", (await searchSources(ua.id, cu.id, "spring launch")).length === 0);
  check("stop-word-only question returns nothing", (await searchSources(ua.id, ca.id, "what is the")).length === 0);
  check("tokens strips stop words and punctuation", tokens("What did we promise?!").join() === "promise");
  const passages = pickPassages(own, "where are the logos");
  check("passage picker chooses the logo paragraph", passages.length > 0 && passages[0].text.includes("Brand / Final"));

  // AI answer: uncited and unknown-citation lines are dropped
  const mock = (lines: unknown) =>
    new MockLanguageModelV4({
      doGenerate: async () => ({
        content: [{ type: "text", text: JSON.stringify({ lines }) }],
        finishReason: { unified: "stop", raw: "stop" },
        usage: { inputTokens: { total: 1, noCache: 1, cacheRead: 0, cacheWrite: 0 }, outputTokens: { total: 1, text: 1, reasoning: 0 } },
        warnings: [],
      }),
    });
  const ps = pickPassages(own, "spring launch cut-downs");
  const good = await aiAnswer("q", ps, mock([
    { kind: "promise", text: "Three cut-downs.", sources: ["S1"] },
    { kind: "promise", text: "Invented claim.", sources: ["S9"] },
    { kind: "asset", text: "Cited as [s1].", sources: ["[s1]"] },
  ]));
  check("keeps validly cited lines", good.lines.length === 2 && good.lines[0].sources[0].title === "Alpha kickoff");
  check("drops line citing an unknown source", !good.lines.some((l) => l.text === "Invented claim."));
  const none = await aiAnswer("q", ps, mock([{ kind: "promise", text: "Uncited.", sources: ["S7"] }]));
  check("all lines uncited -> empty with note", none.lines.length === 0 && !!none.note);

  // free-limit race
  const results = await Promise.all(Array.from({ length: 8 }, () => reserveAnswer(ua.id, false)));
  check("8 racing requests reserve exactly the free limit (3)", results.filter(Boolean).length === 3);
  let ent = await getEntitlement(ua.id);
  check("meter reads 3/3 and blocks", ent.used === 3 && ent.freeLimit === 3 && !ent.canAsk && !ent.premium);
  await refundAnswer(ua.id);
  ent = await getEntitlement(ua.id);
  check("refund frees one answer", ent.used === 2 && ent.canAsk);
  await db.user.update({ where: { id: ua.id }, data: { premiumUntil: new Date(Date.now() + 86400000) } });
  await reserveAnswer(ua.id, true); await reserveAnswer(ua.id, true);
  ent = await getEntitlement(ua.id);
  check("premium is never blocked", ent.premium && ent.canAsk && ent.used === 4);
  await db.user.update({ where: { id: ua.id }, data: { premiumUntil: new Date(Date.now() - 1000) } });
  check("expired premiumUntil is not premium", !(await getEntitlement(ua.id)).premium);

  await db.user.deleteMany({ where: { id: { in: [ua.id, ub.id] } } });
  check("deleting users cascades clients/sources", (await db.source.count({ where: { clientId: { in: [ca.id, cb.id, cu.id] } } })) === 0);
}
main().then(() => { console.log(res.join("\n")); process.exit(res.some((r) => r.startsWith("FAIL")) ? 1 : 0); })
  .catch((e) => { console.log(res.join("\n")); console.error("CRASH", e); process.exit(1); });
