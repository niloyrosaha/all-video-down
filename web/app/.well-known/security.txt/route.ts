import { SITE_URL } from "../../../lib/site";
export const dynamic = "force-static";
export const GET = () => new Response(`Contact: ${SITE_URL}/report/\nExpires: ${new Date(Date.now() + 330 * 864e5).toISOString()}\nPreferred-Languages: en\nCanonical: ${SITE_URL}/.well-known/security.txt\n`);
