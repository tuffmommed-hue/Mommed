import { config } from "dotenv";
import { defineConfig } from "prisma/config";

// Prisma CLI tooling only (migrate, generate). The app reads env through
// src/lib/env.ts. Next loads .env.local; the CLI needs it loaded by hand.
config({ path: ".env.local" });
config({ path: ".env" });

export default defineConfig({
  schema: "prisma/schema.prisma",
  migrations: { path: "prisma/migrations" },
  datasource: {
    // generate does not connect, so a placeholder keeps `postinstall` working
    // on a machine with no database configured yet.
    url: process.env.DATABASE_URL ?? "postgresql://placeholder:placeholder@localhost:5432/placeholder",
  },
});
