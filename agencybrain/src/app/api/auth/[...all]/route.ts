import { toNextJsHandler } from "better-auth/next-js";
import { auth } from "@/lib/auth";

// Required by Better Auth (OAuth callbacks, password-reset links). All app
// writes go through Server Actions; this handler only serves the auth protocol.
export const { GET, POST } = toNextJsHandler(auth);
