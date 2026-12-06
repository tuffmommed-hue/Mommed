import type { MetadataRoute } from "next";
import { env } from "@/lib/env";
import { GUIDES } from "@/lib/seo";

export default function sitemap(): MetadataRoute.Sitemap {
  const base = env.APP_URL.replace(/\/$/, "");
  return [
    { url: `${base}/` },
    { url: `${base}/premium` },
    ...GUIDES.map((g) => ({ url: `${base}/guides/${g.slug}` })),
  ];
}
