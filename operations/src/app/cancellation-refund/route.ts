import { servePublicHtmlPage } from "@/lib/public-html-page";

export function GET() {
  return servePublicHtmlPage("cancellation-refund.html");
}
