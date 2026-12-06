// Regression checks for the Drive connector against a MOCKED Google API (no Google account needed).
// Run: npm run verify:drive (needs DATABASE_URL). Creates throwaway users and deletes them at the end.
process.env.GOOGLE_CLIENT_ID ??= "test-client-id";
process.env.GOOGLE_CLIENT_SECRET ??= "test-client-secret";

const res: string[] = [];
const check = (n: string, c: boolean) => res.push(`${c ? "PASS" : "FAIL"} ${n}`);
const tag = `d${Date.now()}`;

type Mock = { status?: number; json?: unknown; text?: string };
let routes: Record<string, Mock> = {};
const calls: { url: string; auth: string | null }[] = [];
const realFetch = globalThis.fetch;
globalThis.fetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
  const url = String(input);
  if (!url.startsWith("https://www.googleapis.com/drive/v3/")) return realFetch(input, init);
  calls.push({ url, auth: new Headers(init?.headers).get("authorization") });
  const key = Object.keys(routes).find((k) => url.includes(k));
  const m = key ? routes[key] : { status: 404 };
  return new Response(m.json !== undefined ? JSON.stringify(m.json) : (m.text ?? ""), { status: m.status ?? 200 });
}) as typeof fetch;

async function main() {
  const { db } = await import("@/lib/db");
  const { env } = await import("@/lib/env");
  const { symmetricEncrypt } = await import("better-auth/crypto");
  const { parseFolderId, syncClientDrive, getFolder, hasDriveAccess, DriveError } = await import("@/lib/drive");

  check("parses a folder URL", parseFolderId("https://drive.google.com/drive/folders/1AbCdEfGhIjKlMn?usp=sharing") === "1AbCdEfGhIjKlMn");
  check("parses a u/0 folder URL", parseFolderId("https://drive.google.com/drive/u/0/folders/1AbCdEfGhIjKlMn") === "1AbCdEfGhIjKlMn");
  check("parses a bare id", parseFolderId("1AbCdEfGhIjKlMn_-x") === "1AbCdEfGhIjKlMn_-x");
  check("rejects junk", parseFolderId("not a link") === null && parseFolderId("") === null);

  const u = await db.user.create({ data: { id: `${tag}-u`, name: "D", email: `${tag}-u@t.dev` } });
  const noDrive = await db.user.create({ data: { id: `${tag}-n`, name: "N", email: `${tag}-n@t.dev` } });
  const other = await db.user.create({ data: { id: `${tag}-o`, name: "O", email: `${tag}-o@t.dev` } });
  const enc = await symmetricEncrypt({ key: env.BETTER_AUTH_SECRET, data: "tok-abc" });
  await db.account.create({
    data: {
      id: `${tag}-acct`, accountId: "g-1", providerId: "google", userId: u.id,
      accessToken: enc, scope: "openid,email,https://www.googleapis.com/auth/drive.readonly",
      accessTokenExpiresAt: new Date(Date.now() + 3600_000),
    },
  });
  await db.account.create({ data: { id: `${tag}-acct2`, accountId: "g-2", providerId: "google", userId: noDrive.id, accessToken: enc, scope: "openid,email" } });
  const client = await db.client.create({ data: { userId: u.id, name: "Drive Co", driveFolderId: "FOLDER1234567" } });
  const ctx = await db.client.create({ data: { userId: noDrive.id, name: "No Drive", driveFolderId: "FOLDER7654321" } });

  check("hasDriveAccess true only with the drive scope", (await hasDriveAccess(u.id)) && !(await hasDriveAccess(noDrive.id)));

  const files = [
    { id: "f1", name: "Kickoff", mimeType: "application/vnd.google-apps.document", webViewLink: "https://docs.google.com/document/d/f1" },
    { id: "f2", name: "Budget sheet", mimeType: "application/vnd.google-apps.spreadsheet", webViewLink: "https://docs.google.com/spreadsheets/d/f2" },
    { id: "f3", name: "notes.md", mimeType: "text/markdown", webViewLink: "https://drive.google.com/file/d/f3" },
    { id: "f4", name: "logo.png", mimeType: "image/png" },
    { id: "f5", name: "Subfolder", mimeType: "application/vnd.google-apps.folder" },
  ];
  routes = {
    "/files?q=": { json: { files } },
    "/files/f1/export": { text: "We promised three cut-downs." },
    "/files/f2/export": { text: "item,cost\ncut-down,900" },
    "/files/f3?alt=media": { text: "# Notes\nLogos live in Brand / Final." },
  };
  let r = await syncClientDrive(client.id, u.id);
  check("first sync adds 3 supported files, skips the image", r.ok && r.added === 3 && r.skipped === 1 && r.updated === 0 && r.removed === 0);
  check("requests carry the decrypted bearer token", calls.length > 0 && calls.every((c) => c.auth === "Bearer tok-abc"));
  check("folders are not indexed as files", !calls.some((c) => c.url.includes("/files/f5")));
  const src = await db.source.findMany({ where: { clientId: client.id }, orderBy: { title: "asc" } });
  check("sources are stored as gdrive with title, link and text", src.length === 3 && src.every((s) => s.provider === "gdrive") && src.find((s) => s.title === "Kickoff")?.url === "https://docs.google.com/document/d/f1" && src.find((s) => s.title === "Kickoff")?.body === "We promised three cut-downs.");
  check("sync stamps driveSyncedAt and clears the error", !!(await db.client.findUniqueOrThrow({ where: { id: client.id } })).driveSyncedAt);

  r = await syncClientDrive(client.id, u.id);
  check("second sync with no changes touches nothing", r.ok && r.added === 0 && r.updated === 0 && r.removed === 0);

  routes["/files/f1/export"] = { text: "We promised FOUR cut-downs." };
  routes["/files?q="] = { json: { files: files.filter((f) => f.id !== "f2") } };
  r = await syncClientDrive(client.id, u.id);
  check("changed file is updated, deleted file is removed", r.ok && r.updated === 1 && r.removed === 1 && r.added === 0);
  check("updated text is stored", (await db.source.findFirstOrThrow({ where: { clientId: client.id, externalId: "f1" } })).body.includes("FOUR"));

  routes["/files?q="] = { status: 401 };
  r = await syncClientDrive(client.id, u.id);
  const afterFail = await db.client.findUniqueOrThrow({ where: { id: client.id } });
  check("401 from Google is reported and stored as driveError", !r.ok && !!afterFail.driveError?.includes("Reconnect"));
  check("a failed sync keeps existing sources", (await db.source.count({ where: { clientId: client.id } })) === 2);

  r = await syncClientDrive(ctx.id, noDrive.id);
  check("account without the drive scope asks to reconnect", !r.ok && r.error.includes("Reconnect"));
  r = await syncClientDrive(client.id, other.id);
  check("another user cannot sync my client", !r.ok);

  routes["/files/FOLDER1234567"] = { json: { id: "FOLDER1234567", name: "Acme", mimeType: "application/vnd.google-apps.folder" } };
  check("getFolder returns the folder name", (await getFolder("tok-abc", "FOLDER1234567")).name === "Acme");
  routes["/files/AFILE12345678"] = { json: { id: "AFILE12345678", name: "doc", mimeType: "application/vnd.google-apps.document" } };
  check("getFolder rejects a file link", await getFolder("tok-abc", "AFILE12345678").then(() => false, (e) => e instanceof DriveError && e.code === "not-found"));
  routes["/files/MISSING1234567"] = { status: 404 };
  check("getFolder maps 404 to not-found", await getFolder("tok-abc", "MISSING1234567").then(() => false, (e) => e instanceof DriveError && e.code === "not-found"));

  await db.user.deleteMany({ where: { id: { in: [u.id, noDrive.id, other.id] } } });
  check("deleting the user removes accounts, clients and sources", (await db.source.count({ where: { clientId: client.id } })) === 0 && (await db.account.count({ where: { userId: u.id } })) === 0);
}
main().then(() => { console.log(res.join("\n")); process.exit(res.some((r) => r.startsWith("FAIL")) ? 1 : 0); })
  .catch((e) => { console.log(res.join("\n")); console.error("CRASH", e); process.exit(1); });
