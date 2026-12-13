/**
 * Cross-platform build script for Sarathi Smart Solutions
 *
 * Runs natively on Windows, macOS, and Linux without external dependencies
 * or shell-specific commands like 'rm -rf' or 'cp'.
 */

import "./load-local-env.mjs";
import { rm, mkdir, copyFile, readFile, writeFile } from "node:fs/promises";
import { resolve, join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { PUBLIC_FILES, getSiteUrl, renderPublicText } from "./site-config.mjs";
import { VERSIONED_ASSETS, versionAssets, versionHtmlAssets } from "./lib/versioned-assets.mjs";

const ROOT_DIR = resolve(fileURLToPath(new URL(".", import.meta.url)), "..");
const DIST_DIR = join(ROOT_DIR, "dist");

const ASSETS_TO_COPY = PUBLIC_FILES;

function minifyCss(css) {
  return css
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/\s*\n+\s*/g, " ")
    .replace(/\s*([{}:;,])\s*/g, "$1")
    .replace(/;}/g, "}")
    .trim();
}

async function build() {
  // Validate before touching an existing build. Development fallback never enters dist/.
  const siteUrl = getSiteUrl({ production: true });
  // Hash rewritten module content too, so a dependency change also changes its entry URL.
  const sources = new Map(
    await Promise.all(
      VERSIONED_ASSETS.map(async (file) => {
        const raw = await readFile(join(ROOT_DIR, file), "utf8");
        return [file, file === "styles.css" ? minifyCss(raw) : raw];
      })
    )
  );
  const { manifest, files: versionedFiles } = versionAssets(sources);
  console.log("Starting cross-platform production build...");

  // 1. Clean existing dist directory
  await rm(DIST_DIR, { recursive: true, force: true });
  console.log("✓ Cleaned dist/ directory");

  // 2. Create fresh dist directory
  await mkdir(DIST_DIR, { recursive: true });

  // 3. Copy public production assets
  for (const file of ASSETS_TO_COPY) {
    const src = join(ROOT_DIR, file);
    const dest = join(DIST_DIR, file);
    await mkdir(dirname(dest), { recursive: true });
    if (/\.(html|txt|xml)$/.test(file)) {
      let content = renderPublicText(await readFile(src, "utf8"), siteUrl);
      if (file.endsWith(".html")) content = versionHtmlAssets(content, manifest);
      await writeFile(dest, content);
    } else if (file === "styles.css") {
      await writeFile(dest, sources.get("styles.css"));
    } else {
      await copyFile(src, dest);
    }
    console.log(`✓ Copied ${file} -> dist/${file}`);
  }

  for (const [file, content] of versionedFiles) {
    const dest = join(DIST_DIR, file);
    await mkdir(dirname(dest), { recursive: true });
    await writeFile(dest, content);
  }

  console.log(
    `\nBuild complete! ${ASSETS_TO_COPY.length + versionedFiles.size} static assets ready in dist/`
  );
}

build().catch((err) => {
  console.error("Build failed:", err);
  process.exit(1);
});
