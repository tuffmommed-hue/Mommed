"use server";

import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { revalidatePath } from "next/cache";
import { z } from "zod";
import { auth } from "@/lib/auth";
import { db } from "@/lib/db";
import { env } from "@/lib/env";
import { requireUser } from "@/lib/session";
import { hueFor, ownedClient, ownedSource } from "@/lib/clients";
import { getEntitlement, refundAnswer, reserveAnswer } from "@/lib/entitlement";
import { pickPassages, searchSources } from "@/lib/retrieval";
import { aiAnswer, excerptsAnswer, type AnswerBody } from "@/lib/answer";
import { SAMPLE_BODY, SAMPLE_TITLE } from "@/lib/sample";
import { DRIVE_SCOPE, DriveError, driveToken, getFolder, parseFolderId, syncClientDrive } from "@/lib/drive";

export async function signOutAction(): Promise<void> {
  await auth.api.signOut({ headers: await headers() });
  redirect("/");
}

export type ActionState = { error?: string; ok?: string } | undefined;

const MAX_CLIENTS = 100;
const MAX_FILE_BYTES = 200_000;
const MAX_BODY_CHARS = 100_000;
const FILE_EXT = /\.(txt|md|markdown|csv|json|html?)$/i;

const text = (max: number, msg: string) => z.string().trim().min(1, msg).max(max);

// ---------- clients ----------

export async function createClientAction(_: ActionState, form: FormData): Promise<ActionState> {
  const user = await requireUser();
  const parsed = z.object({ name: text(60, "Enter the client's name.") }).safeParse(Object.fromEntries(form));
  if (!parsed.success) return { error: parsed.error.issues[0]?.message };
  const count = await db.client.count({ where: { userId: user.id } });
  if (count >= MAX_CLIENTS) return { error: `You can have up to ${MAX_CLIENTS} clients.` };
  const client = await db.client.create({
    data: { userId: user.id, name: parsed.data.name, hue: hueFor(count) },
  });
  revalidatePath("/app");
  redirect(`/app/clients/${client.id}`);
}

export async function deleteClientAction(form: FormData): Promise<void> {
  const user = await requireUser();
  const id = String(form.get("clientId") ?? "");
  const client = await ownedClient(user.id, id);
  if (!client) redirect("/app");
  await db.client.delete({ where: { id: client.id } });
  revalidatePath("/app");
  redirect("/app");
}

// ---------- sources ----------

export async function addPasteSourceAction(_: ActionState, form: FormData): Promise<ActionState> {
  const user = await requireUser();
  const parsed = z
    .object({
      clientId: z.string().min(1),
      title: text(120, "Give the note a title."),
      body: text(MAX_BODY_CHARS, "Paste some text."),
    })
    .safeParse(Object.fromEntries(form));
  if (!parsed.success) return { error: parsed.error.issues[0]?.message };
  const client = await ownedClient(user.id, parsed.data.clientId);
  if (!client) return { error: "Client not found." };
  await db.source.create({
    data: { clientId: client.id, provider: "paste", title: parsed.data.title, body: parsed.data.body },
  });
  revalidatePath(`/app/clients/${client.id}`);
  return { ok: "Added." };
}

export async function addUploadSourceAction(_: ActionState, form: FormData): Promise<ActionState> {
  const user = await requireUser();
  const clientId = String(form.get("clientId") ?? "");
  const client = await ownedClient(user.id, clientId);
  if (!client) return { error: "Client not found." };
  const file = form.get("file");
  if (!(file instanceof File) || file.size === 0) return { error: "Choose a file." };
  if (!FILE_EXT.test(file.name)) return { error: "Upload a .txt, .md, .csv, .json or .html file." };
  if (file.size > MAX_FILE_BYTES) return { error: "That file is over 200 KB. Split it or paste the part you need." };
  const body = (await file.text()).trim();
  if (!body || body.includes("\u0000")) return { error: "That file is empty or not plain text." };
  await db.source.create({
    data: { clientId: client.id, provider: "upload", title: file.name.slice(0, 120), body: body.slice(0, MAX_BODY_CHARS) },
  });
  revalidatePath(`/app/clients/${client.id}`);
  return { ok: `Added ${file.name}.` };
}

export async function addSampleSourceAction(form: FormData): Promise<void> {
  const user = await requireUser();
  const client = await ownedClient(user.id, String(form.get("clientId") ?? ""));
  if (!client) redirect("/app");
  await db.source.create({
    data: { clientId: client.id, provider: "paste", title: SAMPLE_TITLE, body: SAMPLE_BODY },
  });
  revalidatePath(`/app/clients/${client.id}`);
}

export async function deleteSourceAction(form: FormData): Promise<void> {
  const user = await requireUser();
  const source = await ownedSource(user.id, String(form.get("sourceId") ?? ""));
  if (!source) return;
  await db.source.delete({ where: { id: source.id } });
  revalidatePath(`/app/clients/${source.clientId}`);
}

// ---------- questions ----------

export type AskState =
  | { error?: string; question?: string; result?: AnswerBody & { paywall?: boolean; none?: boolean } }
  | undefined;

export async function askAction(_: AskState, form: FormData): Promise<AskState> {
  const user = await requireUser();
  const parsed = z
    .object({ clientId: z.string().min(1), question: text(500, "Type a question.") })
    .safeParse(Object.fromEntries(form));
  if (!parsed.success) return { error: parsed.error.issues[0]?.message };
  const { clientId, question } = parsed.data;

  const client = await ownedClient(user.id, clientId);
  if (!client) return { error: "Client not found.", question };

  const hits = await searchSources(user.id, client.id, question);
  const passages = pickPassages(hits, question);
  if (passages.length === 0) {
    return { question, result: { mode: "excerpts", lines: [], none: true } };
  }

  let note: string | undefined;
  let paywall = false;
  if (!env.has.ai) {
    note = "AI answers are not switched on for this server. Showing the matching passages.";
  } else {
    const ent = await getEntitlement(user.id);
    if (!ent.canAsk) {
      paywall = true;
      note = `You have used your ${ent.freeLimit} free AI answers this month. Showing the matching passages.`;
    } else if (await reserveAnswer(user.id, ent.premium)) {
      try {
        const body = await aiAnswer(question, passages);
        await db.answer.create({
          data: { clientId: client.id, userId: user.id, question, body: JSON.parse(JSON.stringify(body)) },
        });
        revalidatePath(`/app/clients/${client.id}`);
        revalidatePath("/app");
        return { question, result: body };
      } catch (e) {
        console.error("[ask] AI answer failed", e);
        await refundAnswer(user.id);
        note = "The AI answer failed, so you were not charged. Showing the matching passages.";
      }
    } else {
      paywall = true;
      note = `You have used your ${ent.freeLimit} free AI answers this month. Showing the matching passages.`;
    }
  }
  return { question, result: { ...excerptsAnswer(passages, note), paywall } };
}

// ---------- Google Drive ----------

export async function connectDriveAction(form: FormData): Promise<void> {
  const user = await requireUser();
  const client = await ownedClient(user.id, String(form.get("clientId") ?? ""));
  if (!client) redirect("/app");
  if (!env.has.google) redirect(`/app/clients/${client.id}`);
  // Asks Google for read-only Drive access on top of the sign-in scopes.
  const res = await auth.api.linkSocialAccount({
    body: { provider: "google", scopes: [DRIVE_SCOPE], callbackURL: `/app/clients/${client.id}` },
    headers: await headers(),
  });
  redirect(res.url ?? `/app/clients/${client.id}`);
}

export async function setDriveFolderAction(_: ActionState, form: FormData): Promise<ActionState> {
  const user = await requireUser();
  const client = await ownedClient(user.id, String(form.get("clientId") ?? ""));
  if (!client) return { error: "Client not found." };
  const folderId = parseFolderId(String(form.get("folder") ?? ""));
  if (!folderId) return { error: "Paste the folder's link from Google Drive." };

  // Free plan: one connected folder. Premium: every client.
  const ent = await getEntitlement(user.id);
  if (!ent.premium) {
    const others = await db.client.count({
      where: { userId: user.id, driveFolderId: { not: null }, NOT: { id: client.id } },
    });
    if (others >= 1) return { error: "The free plan connects one client's Drive folder. Premium connects every client." };
  }

  const token = await driveToken(user.id);
  if (!token) return { error: "Connect Google Drive first." };
  try {
    const folder = await getFolder(token, folderId);
    await db.client.update({
      where: { id: client.id },
      data: { driveFolderId: folder.id, driveFolderName: folder.name, driveError: null },
    });
  } catch (e) {
    return { error: e instanceof DriveError ? e.message : "Could not read that folder." };
  }
  const r = await syncClientDrive(client.id, user.id);
  revalidatePath(`/app/clients/${client.id}`);
  if (!r.ok) return { error: r.error };
  return { ok: `Synced: ${r.added} added, ${r.skipped} skipped (unsupported file types).` };
}

export async function syncDriveAction(form: FormData): Promise<void> {
  const user = await requireUser();
  const client = await ownedClient(user.id, String(form.get("clientId") ?? ""));
  if (!client) redirect("/app");
  await syncClientDrive(client.id, user.id);
  revalidatePath(`/app/clients/${client.id}`);
}

export async function disconnectDriveAction(form: FormData): Promise<void> {
  const user = await requireUser();
  const client = await ownedClient(user.id, String(form.get("clientId") ?? ""));
  if (!client) redirect("/app");
  await db.$transaction([
    db.source.deleteMany({ where: { clientId: client.id, provider: "gdrive" } }),
    db.client.update({
      where: { id: client.id },
      data: { driveFolderId: null, driveFolderName: null, driveSyncedAt: null, driveError: null },
    }),
  ]);
  revalidatePath(`/app/clients/${client.id}`);
}
