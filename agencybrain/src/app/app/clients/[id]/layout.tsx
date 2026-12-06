import { notFound } from "next/navigation";
import { ownedClient } from "@/lib/clients";
import { requireUser } from "@/lib/session";

// The ownership check lives in the layout, outside loading.tsx's Suspense
// boundary, so a client that is missing or belongs to someone else answers
// with a real 404 status instead of a streamed 200.
export default async function ClientLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ id: string }>;
}) {
  const user = await requireUser();
  const { id } = await params;
  if (!(await ownedClient(user.id, id))) notFound();
  return children;
}
