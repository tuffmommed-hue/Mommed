import { NextResponse } from "next/server";
import { cronAuthorized } from "@/lib/cron";
import { db } from "@/lib/db";
import { syncClientDrive } from "@/lib/drive";

const BATCH = 25;

// Daily refresh of every connected Drive folder, least recently synced first.
export async function GET(req: Request) {
  if (!cronAuthorized(req)) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  const clients = await db.client.findMany({
    where: { driveFolderId: { not: null } },
    orderBy: { driveSyncedAt: { sort: "asc", nulls: "first" } },
    take: BATCH,
    select: { id: true, userId: true },
  });
  let ok = 0;
  let failed = 0;
  for (const c of clients) {
    const r = await syncClientDrive(c.id, c.userId);
    if (r.ok) ok++;
    else failed++;
  }
  return NextResponse.json({ checked: clients.length, ok, failed });
}
