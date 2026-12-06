import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { auth } from "@/lib/auth";

// Sessions are read on the server only. Pages and Server Actions call these
// themselves; there is no middleware standing in for a permission check.
export async function getSession() {
  return auth.api.getSession({ headers: await headers() });
}

export async function requireUser() {
  const session = await getSession();
  if (!session) redirect("/sign-in");
  return session.user;
}

export async function redirectIfSignedIn() {
  if (await getSession()) redirect("/app");
}
