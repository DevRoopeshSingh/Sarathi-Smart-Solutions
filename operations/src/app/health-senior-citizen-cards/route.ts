import { servePublicHtmlPage } from "@/lib/public-html-page";

export function GET() {
  return servePublicHtmlPage("health-senior-citizen-cards.html");
}
