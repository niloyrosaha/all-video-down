import type { MetadataRoute } from "next";
import { SITE_URL } from "../lib/site";
export const dynamic = "force-static";
export default (): MetadataRoute.Sitemap => ["", "extension/", "own-videos/", "report/", "terms/", "privacy/"].map((path) => ({ url: `${SITE_URL}/${path}` }));
