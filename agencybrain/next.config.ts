import type { NextConfig } from "next";

// Pages read the database directly in server components, so every route is
// dynamic. Cache Components (scaffold default) would force Suspense around
// each per-request read, so it stays off.
const nextConfig: NextConfig = {
  cacheComponents: false,
  partialPrefetching: false,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
