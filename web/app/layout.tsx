import type { Metadata, Viewport } from "next";
import "@fontsource-variable/onest";
import { SITE_URL } from "../lib/site";
import "./tokens.css";
import "./globals.css";

const description = "Save public TikTok, Facebook and Instagram videos that are yours or that you have permission to keep. Free, with no account.";
export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: "Download your TikTok, Facebook and Instagram videos | Namao", template: "%s | Namao" },
  description,
  openGraph: { siteName: "Namao", type: "website", description, images: [{ url: "/share.png", width: 1200, height: 630, alt: "Namao: download your TikTok, Facebook and Instagram videos" }] },
  twitter: { card: "summary_large_image" },
  icons: { icon: [{ url: "/icon.svg", type: "image/svg+xml" }, { url: "/icon-192.png", sizes: "192x192" }], apple: "/apple-icon.png" },
  referrer: "strict-origin-when-cross-origin",
};
export const viewport: Viewport = { themeColor: "#060b12", colorScheme: "dark" };

export default function Layout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
