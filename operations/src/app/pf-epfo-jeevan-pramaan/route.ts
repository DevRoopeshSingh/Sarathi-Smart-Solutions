import { servePublicHtmlPage } from "@/lib/public-html-page";

export function GET() {
  return servePublicHtmlPage("pf-epfo-jeevan-pramaan.html");
}
