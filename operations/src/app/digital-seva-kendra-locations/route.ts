import { servePublicHtmlPage } from "@/lib/public-html-page";

export function GET() {
  return servePublicHtmlPage("digital-seva-kendra-locations.html");
}
