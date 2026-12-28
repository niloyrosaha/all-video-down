export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000").replace(/\/$/, "");
export const UPDATED = "27 December 2026";

// Paste each store page's address here once the extension is approved.
// Until then the site shows that store as "Coming soon".
export const stores = [
  { id: "chrome", name: "Chrome", store: "Chrome Web Store", also: "Also for Brave, Opera and Vivaldi", url: "" },
  { id: "edge", name: "Edge", store: "Microsoft Edge Add-ons", also: "For Microsoft Edge", url: "" },
  { id: "firefox", name: "Firefox", store: "Firefox Add-ons", also: "On computer and Android", url: "" },
] as const satisfies readonly { id: string; name: string; store: string; also: string; url: string }[];
