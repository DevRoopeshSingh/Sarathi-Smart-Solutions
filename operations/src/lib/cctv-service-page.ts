import fs from "node:fs/promises";
import path from "node:path";
import { publicRuntimeMeta, publicSiteUrl } from "./public-site";

export async function cctvServicePage(filename: string): Promise<Response> {
  const template = await fs.readFile(path.join(process.cwd(), "public", filename), "utf8");
  const { mapsApiKey, leadEndpointUrl, ga4MeasurementId } = publicRuntimeMeta();
  const rendered = template
    .replaceAll("__SITE_URL__", publicSiteUrl())
    .replaceAll("__GOOGLE_MAPS_API_KEY__", mapsApiKey)
    .replaceAll("__LEAD_ENDPOINT_URL__", leadEndpointUrl)
    .replaceAll("__GA4_MEASUREMENT_ID__", ga4MeasurementId);
  return new Response(rendered, {
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "public, max-age=0, must-revalidate"
    }
  });
}
