import { servePublicHtmlPage } from "@/lib/public-html-page";

// Serve the same standalone document as Cloudflare Pages, without the CCTV layout.
export function GET() {
  return servePublicHtmlPage("digital-seva-kendra.html");
}
