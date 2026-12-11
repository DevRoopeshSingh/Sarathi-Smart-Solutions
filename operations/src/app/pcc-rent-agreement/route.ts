import { servePublicHtmlPage } from "@/lib/public-html-page";

export function GET() {
  return servePublicHtmlPage("pcc-rent-agreement.html");
}
