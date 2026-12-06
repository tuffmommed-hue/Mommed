// Runs once when the server boots. Importing the env module here makes a bad
// or missing environment fail at startup, not on the first request.
export async function register() {
  await import("@/lib/env");
}
