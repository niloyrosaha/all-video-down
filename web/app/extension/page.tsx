import { existsSync, readFileSync } from "node:fs";
import type { Metadata } from "next";
import { Page } from "../../components/Shell";
import { Stores } from "../../components/Stores";
import { SITE_URL } from "../../lib/site";

export const metadata: Metadata = { title: "Browser extension", description: "Open a public TikTok, Facebook or Instagram video in Namao with one click.", alternates: { canonical: "/extension/" } };

export default function Extension() {
  const manual = existsSync("public/downloads/namao-extension.zip") && existsSync("extension-site.txt")
    && readFileSync("extension-site.txt", "utf8").trim() === SITE_URL;
  return (
    <Page title="Save with Namao, from any tab" intro="Click the button on a public video page and it opens here, ready to save. You can also right-click a link to a video.">
      <Stores />
      {manual && <>
        <h2>Install it yourself today</h2>
        <p>If your store says "Coming soon", you can add the extension by hand in Chrome, Edge, Brave, Opera or Vivaldi. It won't update by itself, so switch to the store version when it's out.</p>
        <ol>
          <li><a href="/downloads/namao-extension.zip" download>Download the extension</a> and unzip it. Keep the folder, because the browser reads it from there.</li>
          <li>Open <code>chrome://extensions</code>. In Edge, open <code>edge://extensions</code>.</li>
          <li>Turn on Developer mode.</li>
          <li>Choose Load unpacked and pick the unzipped folder.</li>
          <li>Click the puzzle icon and pin Namao, so the button stays in view.</li>
        </ol>
      </>}
      <h2>What it can and can't see</h2>
      <ul>
        <li>It does nothing until you click it. Then it reads that page's address and opens it here.</li>
        <li>It never reads your logins, cookies, messages or page content.</li>
        <li>It can't save private videos.</li>
      </ul>
    </Page>
  );
}
