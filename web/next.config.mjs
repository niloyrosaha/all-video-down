import { PHASE_DEVELOPMENT_SERVER } from "next/constants.js";

/** The live site is plain files: no Next.js server runs, so there is none to attack. */
export default (phase) => phase === PHASE_DEVELOPMENT_SERVER
  ? { trailingSlash: true, skipTrailingSlashRedirect: true, async rewrites() {
      return [{ source: "/api/:path*", destination: "http://127.0.0.1:8000/api/:path*" }];
    } }
  : { output: "export", trailingSlash: true, poweredByHeader: false, images: { unoptimized: true } };
