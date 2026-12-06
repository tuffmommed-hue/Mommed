import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { AnswerView, parseBody } from "@/components/answer-view";
import { Button, Card } from "@/components/ui";
import { db } from "@/lib/db";
import { ownedClient, swatch } from "@/lib/clients";
import { hasDriveAccess } from "@/lib/drive";
import { requireUser } from "@/lib/session";
import {
  addSampleSourceAction,
  deleteClientAction,
  deleteSourceAction,
} from "../../actions";
import { AskForm } from "../ask-form";
import { DriveCard } from "../drive-card";
import { PasteForm, UploadForm } from "../source-forms";

export const metadata: Metadata = { title: "Client" };

const PROVIDER: Record<string, string> = { paste: "note", upload: "file", gdrive: "drive" };

export default async function ClientPage({ params }: { params: Promise<{ id: string }> }) {
  const user = await requireUser();
  const { id } = await params;
  const client = await ownedClient(user.id, id);
  if (!client) notFound();

  const [sources, answers, driveConnected] = await Promise.all([
    db.source.findMany({
      where: { clientId: client.id },
      orderBy: { createdAt: "desc" },
      select: { id: true, title: true, provider: true, createdAt: true, body: true },
    }),
    db.answer.findMany({ where: { clientId: client.id, userId: user.id }, orderBy: { createdAt: "desc" }, take: 10 }),
    hasDriveAccess(user.id),
  ]);

  const step = sources.length === 0 ? 2 : answers.length === 0 ? 3 : 0;

  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-5 py-10">
      <div className="flex items-center gap-3">
        <span aria-hidden className="size-3 flex-none rounded-[4px]" style={{ background: swatch(client.hue) }} />
        <h1 className="font-display text-4xl leading-none">{client.name}</h1>
      </div>
      <p className="mt-3 text-sm text-mute">
        Only this client&apos;s sources are searched. Nothing from other clients can appear here.
      </p>

      {step > 0 ? (
        <p className="num mt-6 rounded-[10px] border border-line px-4 py-3 text-sm text-mute">
          Step {step} of 3:{" "}
          {step === 2
            ? "add a document on the right, or use the sample to try it now."
            : "ask a question about this client."}
        </p>
      ) : null}

      <div className="mt-8 grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,22rem)]">
        <div className="grid content-start gap-6">
          <Card>
            <h2 className="mb-4 font-display text-3xl leading-none">Ask</h2>
            {sources.length === 0 ? (
              <p className="text-mute">Add a source first. Answers are built only from what you add for this client.</p>
            ) : (
              <AskForm clientId={client.id} clientName={client.name} />
            )}
          </Card>

          <section aria-labelledby="history">
            <h2 id="history" className="mb-3 font-display text-3xl leading-none">
              Past answers
            </h2>
            {answers.length === 0 ? (
              <p className="rounded-2xl border border-dashed border-line p-5 text-mute">
                Cited AI answers you generate are saved here. Ask a question above to create the first one.
              </p>
            ) : (
              <ul className="grid gap-4">
                {answers.map((a) => {
                  const body = parseBody(a.body);
                  return (
                    <li key={a.id} className="rounded-2xl border border-line bg-panel p-5">
                      <p className="font-semibold">{a.question}</p>
                      <p className="num mb-3 text-[13px] text-mute">{a.createdAt.toISOString().slice(0, 10)}</p>
                      {body ? <AnswerView body={body} /> : <p className="text-mute">This answer could not be read.</p>}
                    </li>
                  );
                })}
              </ul>
            )}
          </section>
        </div>

        <div className="grid content-start gap-6">
          <Card>
            <h2 className="mb-4 font-display text-3xl leading-none">Sources</h2>
            {sources.length === 0 ? (
              <div className="grid gap-3">
                <p className="text-mute">
                  Nothing indexed yet. Paste a note or upload a file below, and it will show up here.
                </p>
                <form action={addSampleSourceAction}>
                  <input type="hidden" name="clientId" value={client.id} />
                  <Button type="submit" variant="ghost">
                    Add a sample document
                  </Button>
                </form>
              </div>
            ) : (
              <ul className="grid gap-2">
                {sources.map((s) => (
                  <li key={s.id} className="flex items-center gap-3 rounded-[10px] border border-line px-3 py-2">
                    <span className="grid min-w-0 flex-1">
                      <span className="truncate font-medium">{s.title}</span>
                      <span className="num text-xs text-mute">
                        {PROVIDER[s.provider] ?? s.provider} · {s.body.length.toLocaleString("en-US")} chars
                      </span>
                    </span>
                    <form action={deleteSourceAction}>
                      <input type="hidden" name="sourceId" value={s.id} />
                      <Button type="submit" variant="ghost" className="min-h-9 px-3 text-sm" aria-label={`Remove ${s.title}`}>
                        Remove
                      </Button>
                    </form>
                  </li>
                ))}
              </ul>
            )}
          </Card>

          <Card>
            <details open={sources.length === 0}>
              <summary className="cursor-pointer font-semibold">Paste a note</summary>
              <div className="mt-4">
                <PasteForm clientId={client.id} />
              </div>
            </details>
            <hr className="my-4 border-line" />
            <details>
              <summary className="cursor-pointer font-semibold">Upload a file</summary>
              <div className="mt-4">
                <UploadForm clientId={client.id} />
              </div>
            </details>
          </Card>

          <DriveCard client={client} connected={driveConnected} />

          <details className="text-sm text-mute">
            <summary className="cursor-pointer">Delete this client</summary>
            <form action={deleteClientAction} className="mt-3 grid gap-2">
              <input type="hidden" name="clientId" value={client.id} />
              <p>This permanently removes the client, its sources and its saved answers.</p>
              <Button type="submit" variant="ghost" className="w-fit border-danger text-danger">
                Delete {client.name}
              </Button>
            </form>
          </details>
        </div>
      </div>
    </main>
  );
}
