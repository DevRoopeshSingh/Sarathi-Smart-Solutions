/** Production origin shared by native metadata and static service responses. */
export function publicSiteUrl(): string {
  const url = new URL(process.env.PUBLIC_SITE_URL || "https://sarathismartsolutions.in");
  if (
    url.protocol !== "https:" ||
    url.username ||
    url.password ||
    url.pathname !== "/" ||
    url.search ||
    url.hash
  ) {
    throw new Error("PUBLIC_SITE_URL must be a public HTTPS origin without a path or credentials.");
  }
  return url.origin;
}

/** Validated optional runtime configuration values exposed via public meta tags. */
export function publicRuntimeMeta() {
  const rawMapsKey = process.env.GOOGLE_MAPS_API_KEY?.trim() || "";
  const mapsApiKey = /^[A-Za-z0-9_-]+$/.test(rawMapsKey) ? rawMapsKey : "";
  const rawEndpoint = process.env.LEAD_ENDPOINT_URL?.trim() || "";
  let leadEndpointUrl = "";
  if (rawEndpoint) {
    try {
      if (new URL(rawEndpoint).protocol === "https:") leadEndpointUrl = rawEndpoint;
    } catch {
      leadEndpointUrl = "";
    }
  }
  const rawGa4 = process.env.GA4_MEASUREMENT_ID?.trim() || "";
  const ga4MeasurementId = /^G-[A-Z0-9]+$/i.test(rawGa4) ? rawGa4 : "";
  return { mapsApiKey, leadEndpointUrl, ga4MeasurementId };
}
