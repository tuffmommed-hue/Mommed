import { auth } from "@/lib/auth";
import { db } from "@/lib/db";

// Read-only Google Drive connector. One folder per client, top level only.

export const DRIVE_SCOPE = "https://www.googleapis.com/auth/drive.readonly";
const API = "https://www.googleapis.com/drive/v3";
const MAX_FILES = 50;
const MAX_CHARS = 100_000;
const FOLDER = "application/vnd.google-apps.folder";

export type DriveFile = { id: string; name: string; mimeType: string; webViewLink?: string };

export class DriveError extends Error {
  constructor(
    public code: "auth" | "not-found" | "other",
    message: string,
  ) {
    super(message);
  }
}

// Accepts a pasted folder link or a bare folder id.
export function parseFolderId(input: string): string | null {
  const s = input.trim();
  const fromUrl = s.match(/\/folders\/([A-Za-z0-9_-]{10,})/) ?? s.match(/[?&]id=([A-Za-z0-9_-]{10,})/);
  if (fromUrl) return fromUrl[1];
  return /^[A-Za-z0-9_-]{10,}$/.test(s) ? s : null;
}

async function gget(token: string, url: string): Promise<Response> {
  const res = await fetch(url, { headers: { Authorization: `Bearer ${token}` } });
  if (res.status === 401) throw new DriveError("auth", "Google rejected the saved access. Reconnect Drive.");
  if (res.status === 403) throw new DriveError("auth", "This Google account cannot read that folder.");
  if (res.status === 404) throw new DriveError("not-found", "Folder not found. Check the link and its sharing.");
  if (!res.ok) throw new DriveError("other", `Google Drive returned ${res.status}.`);
  return res;
}

export async function getFolder(token: string, folderId: string): Promise<{ id: string; name: string }> {
  const res = await gget(token, `${API}/files/${folderId}?fields=id,name,mimeType&supportsAllDrives=true`);
  const f = (await res.json()) as { id: string; name: string; mimeType: string };
  if (f.mimeType !== FOLDER) throw new DriveError("not-found", "That link is a file, not a folder.");
  return { id: f.id, name: f.name };
}

export async function listFolder(token: string, folderId: string): Promise<DriveFile[]> {
  const q = encodeURIComponent(`'${folderId}' in parents and trashed = false`);
  const fields = encodeURIComponent("files(id,name,mimeType,webViewLink)");
  const res = await gget(
    token,
    `${API}/files?q=${q}&fields=${fields}&pageSize=${MAX_FILES}&orderBy=modifiedTime%20desc&supportsAllDrives=true&includeItemsFromAllDrives=true`,
  );
  return ((await res.json()) as { files?: DriveFile[] }).files ?? [];
}

const EXPORT: Record<string, string> = {
  "application/vnd.google-apps.document": "text/plain",
  "application/vnd.google-apps.presentation": "text/plain",
  "application/vnd.google-apps.spreadsheet": "text/csv",
};
const PLAIN = new Set(["text/plain", "text/markdown", "text/csv", "application/json", "text/html"]);

// Returns the file's text, or null for types we do not index (PDFs, images, ...).
export async function fetchText(token: string, file: DriveFile): Promise<string | null> {
  let url: string;
  if (EXPORT[file.mimeType]) {
    url = `${API}/files/${file.id}/export?mimeType=${encodeURIComponent(EXPORT[file.mimeType])}`;
  } else if (PLAIN.has(file.mimeType)) {
    url = `${API}/files/${file.id}?alt=media&supportsAllDrives=true`;
  } else {
    return null;
  }
  const text = (await (await gget(token, url)).text()).trim();
  if (!text || text.includes("\u0000")) return null;
  return text.slice(0, MAX_CHARS);
}

export async function hasDriveAccess(userId: string): Promise<boolean> {
  const accounts = await db.account.findMany({ where: { userId, providerId: "google" }, select: { scope: true } });
  return accounts.some((a) => a.scope?.includes("drive.readonly"));
}

// A valid Drive access token for this user, or null if Drive is not connected
// with read access. Better Auth decrypts, and refreshes when near expiry.
export async function driveToken(userId: string): Promise<string | null> {
  const accounts = await db.account.findMany({ where: { userId, providerId: "google" } });
  const account = accounts.find((a) => a.scope?.includes("drive.readonly"));
  if (!account) return null;
  try {
    const { accessToken } = await auth.api.getAccessToken({ body: { accountId: account.id, userId } });
    return accessToken || null;
  } catch {
    return null;
  }
}

export type SyncSummary = { ok: true; added: number; updated: number; removed: number; skipped: number } | { ok: false; error: string };

// Mirror a client's Drive folder into its Sources. Idempotent.
export async function syncClientDrive(clientId: string, userId: string): Promise<SyncSummary> {
  const client = await db.client.findFirst({ where: { id: clientId, userId } });
  if (!client?.driveFolderId) return { ok: false, error: "No Drive folder is connected." };

  const fail = async (error: string): Promise<SyncSummary> => {
    await db.client.update({ where: { id: client.id }, data: { driveError: error } });
    return { ok: false, error };
  };

  const token = await driveToken(userId);
  if (!token) return fail("Drive access expired. Reconnect Google Drive.");
  try {
    const files = (await listFolder(token, client.driveFolderId)).filter((f) => f.mimeType !== FOLDER);
    const seen: string[] = [];
    let added = 0;
    let updated = 0;
    let skipped = 0;
    for (const file of files) {
      const body = await fetchText(token, file);
      if (!body) {
        skipped++;
        continue;
      }
      seen.push(file.id);
      const key = { clientId: client.id, provider: "gdrive" as const, externalId: file.id };
      const existing = await db.source.findUnique({ where: { clientId_provider_externalId: key } });
      if (!existing) {
        await db.source.create({ data: { ...key, title: file.name.slice(0, 120), url: file.webViewLink ?? null, body } });
        added++;
      } else if (existing.body !== body || existing.title !== file.name.slice(0, 120)) {
        await db.source.update({
          where: { id: existing.id },
          data: { title: file.name.slice(0, 120), url: file.webViewLink ?? null, body },
        });
        updated++;
      }
    }
    // Files removed from the folder disappear from the index.
    const { count: removed } = await db.source.deleteMany({
      where: { clientId: client.id, provider: "gdrive", NOT: { externalId: { in: seen } } },
    });
    await db.client.update({ where: { id: client.id }, data: { driveSyncedAt: new Date(), driveError: null } });
    return { ok: true, added, updated, removed, skipped };
  } catch (e) {
    if (e instanceof DriveError) return fail(e.message);
    console.error("[drive] sync failed", e);
    return fail("Drive sync failed. Try again.");
  }
}
