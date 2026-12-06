import Link from "next/link";
import { z } from "zod";
import { Notice, Tag } from "@/components/ui";
import type { AnswerBody, AnswerLine } from "@/lib/answer";

const LABEL: Record<AnswerLine["kind"], string> = {
  promise: "promise",
  asset: "asset",
  deadline: "deadline",
  excerpt: "passage",
};
const ORDER: AnswerLine["kind"][] = ["promise", "asset", "deadline", "excerpt"];

const stored = z.object({
  mode: z.enum(["ai", "excerpts"]),
  note: z.string().optional(),
  lines: z.array(
    z.object({
      kind: z.enum(["promise", "asset", "deadline", "excerpt"]),
      text: z.string(),
      sources: z.array(
        z.object({ id: z.string(), title: z.string(), provider: z.string(), url: z.string().nullable() }),
      ),
    }),
  ),
});

// Answers are stored as JSON; validate on the way out instead of trusting a cast.
export function parseBody(json: unknown): AnswerBody | null {
  const r = stored.safeParse(json);
  return r.success ? r.data : null;
}

type Props = { body: AnswerBody & { paywall?: boolean; none?: boolean } };

export function AnswerView({ body }: Props) {
  if (body.none || body.lines.length === 0) {
    return (
      <div className="grid gap-2">
        <Notice tone="info">
          {body.note ?? "Nothing in this client's sources matches. Add a document that covers it, or try other words."}
        </Notice>
      </div>
    );
  }
  const lines = [...body.lines].sort((a, b) => ORDER.indexOf(a.kind) - ORDER.indexOf(b.kind));
  return (
    <div className="grid gap-3">
      {body.note ? (
        <Notice tone="info">
          {body.note}{" "}
          {body.paywall ? (
            <Link href="/premium" className="text-ink underline underline-offset-4">
              See premium
            </Link>
          ) : null}
        </Notice>
      ) : null}
      <ul className="grid gap-3 border-l-2 border-accent pl-4">
        {lines.map((l, i) => (
          <li key={i} className="grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3">
            <Tag kind={l.kind}>{LABEL[l.kind]}</Tag>
            <div className="grid gap-1">
              <p className="whitespace-pre-line">{l.text}</p>
              <p className="flex flex-wrap gap-x-3 gap-y-1 text-[13px] text-mute">
                {l.sources.map((s) =>
                  s.url ? (
                    <a key={s.id} href={s.url} className="underline underline-offset-4 hover:text-ink">
                      {s.title}
                    </a>
                  ) : (
                    <span key={s.id}>{s.title}</span>
                  ),
                )}
              </p>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
