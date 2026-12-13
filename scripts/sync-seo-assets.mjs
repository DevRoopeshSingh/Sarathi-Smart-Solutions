/** Keep public pages, their runtime assets and native crawl data in operations. */
import { copyFile, mkdir, readFile, writeFile, rm } from "node:fs/promises";
import { dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { PUBLIC_FILES } from "./site-config.mjs";

const files = PUBLIC_FILES.filter(
  (file) =>
    file === "01_icon_primary.png" ||
    file === "styles.css" ||
    file === "app.js" ||
    file === "locator.js" ||
    file === "recommendation.mjs" ||
    file === "image-loading.mjs" ||
    file === "digital-seva-kendra.js" ||
    file === "sarathi-digital-seva.vcf" ||
    file.startsWith("assets/brand/") ||
    file.startsWith("assets/images/seva-") ||
    file.startsWith("assets/digital-seva/") ||
    file.endsWith(".webp") ||
    file.endsWith(".html")
);
for (const file of files) {
  const destination = new URL(`../operations/public/${file}`, import.meta.url);
  await mkdir(dirname(fileURLToPath(destination)), { recursive: true });
  await copyFile(new URL(`../${file}`, import.meta.url), destination);
}
// The native homepage mounts the static body and imports its CSS from the public layout.
await copyFile(
  new URL("../styles.css", import.meta.url),
  new URL("../operations/src/app/(public)/public.css", import.meta.url)
);
await copyFile(
  new URL("../recommendation.mjs", import.meta.url),
  new URL("../operations/src/lib/recommendation.mjs", import.meta.url)
);
const sitemap = await readFile(new URL("../sitemap.xml", import.meta.url), "utf8");
const entries = [...sitemap.matchAll(/<url>([\s\S]*?)<\/url>/g)].map(([, entry]) => ({
  path: /<loc>__SITE_URL__([^<]*)<\/loc>/.exec(entry)[1],
  lastModified: /<lastmod>([^<]*)<\/lastmod>/.exec(entry)[1]
}));
await writeFile(
  new URL("../operations/src/lib/seo-sitemap.json", import.meta.url),
  JSON.stringify(entries, null, 2) + "\n"
);
// Remove stale unreferenced assets and files owned by Next.js metadata routes.
for (const stale of [
  "../operations/public/sitemap.xml",
  "../operations/public/robots.txt",
  "../operations/public/assets/images/seva-business-gst.jpg",
  "../operations/public/assets/images/seva-pharmacy-fda.jpg",
  "../operations/public/assets/brand/partners/tuya.svg",
  "../operations/public/assets/brand/partners/yale.png"
]) {
  await rm(new URL(stale, import.meta.url), { force: true });
}
console.log(`Synced ${files.length} SEO assets and ${entries.length} sitemap entries.`);
