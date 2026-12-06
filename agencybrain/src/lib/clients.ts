import { cache } from "react";
import { db } from "@/lib/db";

// Ownership check used by every action and page that touches a client.
// A client that exists but belongs to someone else is indistinguishable from
// one that does not exist.
// cache() dedupes the layout and page lookups within one request.
export const ownedClient = cache((userId: string, clientId: string) =>
  db.client.findFirst({ where: { id: clientId, userId } }),
);

export function ownedSource(userId: string, sourceId: string) {
  return db.source.findFirst({ where: { id: sourceId, client: { userId } } });
}

const HUES = [230, 340, 150, 30, 280, 190];
export const hueFor = (index: number) => HUES[index % HUES.length];
export const swatch = (hue: number) => `hsl(${hue} 70% 62%)`;
