// After the build: allow each page to run only the scripts it was built with.
// Anything injected later has no matching fingerprint, so the browser refuses it.
import { createHash } from "node:crypto";
import { readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { brotliCompressSync, gzipSync } from "node:zlib";

const pages = (dir) => readdirSync(dir).flatMap((name) => {
  const path = join(dir, name);
  return statSync(path).isDirectory() ? pages(path) : path.endsWith(".html") ? [path] : [];
});

let count = 0;
for (const page of pages("out")) {
  let html = readFileSync(page, "utf8");
  if (/<[^>]+\sstyle="/.test(html.replace(/<script[\s\S]*?<\/script>/g, ""))) throw new Error(`${page} has an inline style, which the policy blocks`);
  const prints = new Set();
  for (const [, attributes, code] of html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)) {
    if (!/\ssrc=/.test(attributes)) prints.add(`'sha256-${createHash("sha256").update(code).digest("base64")}'`);
  }
  const policy = ["default-src 'self'", `script-src 'self' ${[...prints].join(" ")}`, "style-src 'self'",
    "img-src 'self'", "connect-src 'self'", "font-src 'self'", "object-src 'none'", "base-uri 'none'", "form-action 'self'"].join("; ");
  if (!html.includes('<meta charSet="utf-8"/>')) throw new Error(`${page} has no charset tag to follow`);
  html = html.replace('<meta charSet="utf-8"/>', `<meta charSet="utf-8"/><meta http-equiv="Content-Security-Policy" content="${policy}"/>`);
  writeFileSync(page, html);
  count++;
}

// Compress once here, so the edge server does not do it again for every visitor.
const files = (dir) => readdirSync(dir).flatMap((name) => {
  const path = join(dir, name);
  return statSync(path).isDirectory() ? files(path) : [path];
});
for (const file of files("out")) {
  if (!/\.(html|js|css|txt|svg|xml|json)$/.test(file)) continue;
  const data = readFileSync(file);
  if (data.length < 1024) continue;
  writeFileSync(`${file}.br`, brotliCompressSync(data));
  writeFileSync(`${file}.gz`, gzipSync(data, { level: 9 }));
}
console.log(`Locked ${count} pages`);
