/** Shared URL configuration for the local server and production build. */
export const PUBLIC_FILES = Object.freeze([
  "_headers",
  "_redirects",
  "index.html",
  "cctv-installation-mira-bhayandar.html",
  "cctv-repair-amc-mira-bhayandar.html",
  "housing-society-cctv-mira-bhayandar.html",
  "wifi-networking-mira-bhayandar.html",
  "smart-home-automation-mira-bhayandar.html",
  "assets/images/camera-mounting-480.webp",
  "assets/images/camera-mounting-960.webp",
  "assets/images/camera-mounting-1200.webp",
  "assets/images/dvr-nvr-rack-480.webp",
  "assets/images/dvr-nvr-rack-960.webp",
  "assets/images/dvr-nvr-rack-1200.webp",
  "assets/images/cable-casing-finish-480.webp",
  "assets/images/cable-casing-finish-960.webp",
  "assets/images/cable-casing-finish-1200.webp",
  "assets/images/wifi-ap-installation-480.webp",
  "assets/images/wifi-ap-installation-960.webp",
  "assets/images/wifi-ap-installation-1200.webp",
  "assets/images/cable-management-before-480.webp",
  "assets/images/cable-management-before-960.webp",
  "assets/images/cable-management-before-1200.webp",
  "assets/images/cable-management-after-480.webp",
  "assets/images/cable-management-after-960.webp",
  "assets/images/cable-management-after-1200.webp",

  "styles.css",
  "app.js",
  "locator.js",
  "recommendation.mjs",
  "image-loading.mjs",
  "01_icon_primary.png",
  "assets/brand/sarathi-cctv-logo-pack/sarathi-logo-dark.svg",
  "assets/brand/sarathi-cctv-logo-pack/sarathi-logo-light.svg",
  "assets/brand/sarathi-cctv-logo-pack/sarathi-logo-light-2048.png",
  "assets/brand/sarathi-cctv-logo-pack/favicon/favicon-light.svg",
  "assets/brand/sarathi-cctv-logo-pack/favicon/favicon-dark.svg",
  "assets/brand/sarathi-cctv-logo-pack/favicon/favicon-light-32.png",
  "assets/brand/sarathi-cctv-logo-pack/favicon/favicon-light-128.png",
  "assets/brand/sarathi-cctv-logo-pack/favicon/favicon-light-256.png",
  "assets/brand/partners/hikvision.svg",
  "assets/brand/partners/cpplus.svg",
  "assets/brand/partners/dahua.svg",
  "assets/brand/partners/tplink.svg",
  "assets/brand/partners/ubiquiti.svg",
  "assets/brand/partners/yale.svg",
  "assets/brand/partners/godrej.svg",
  "assets/brand/partners/tuya.svg",

  "robots.txt",
  "sitemap.xml",
  "privacy.html",
  "terms.html",
  "warranty-policy.html",
  "amc-policy.html",
  "cancellation-refund.html",
  "digital-seva-kendra.html",
  "digital-seva-kendra-services.html",
  "digital-seva-kendra-print.html",
  "digital-seva-kendra-locations.html",
  "digital-seva-kendra-contact.html",
  "maharashtra-certificates.html",
  "gazette-affidavit-services.html",
  "property-7-12-records.html",
  "rto-driving-license-services.html",
  "health-senior-citizen-cards.html",
  "pcc-rent-agreement.html",
  "pf-epfo-jeevan-pramaan.html",
  "utility-ration-irctc.html",
  "digital-seva-kendra.js",
  "sarathi-digital-seva.vcf",
  "marketing-kit.html",
  "404.html",
  "assets/images/camera-mounting.jpg",
  "assets/images/dvr-nvr-rack.jpg",
  "assets/images/cable-casing-finish.jpg",
  "assets/images/wifi-ap-installation.jpg",
  "assets/images/cable-management-before.jpg",
  "assets/images/cable-management-after.jpg",
  "assets/images/seva-citizen-services.jpg",
  "assets/images/seva-business-gst.jpg",
  "assets/images/seva-pharmacy-fda.jpg",
  "assets/digital-seva/hero-digital-desk.svg",
  "assets/digital-seva/fast-print-xerox-pvc.svg",
  "assets/digital-seva/service-cards/aadhaar-card-sample.png",
  "assets/digital-seva/service-cards/aadhaar-logo.svg",
  "assets/digital-seva/service-cards/a3-lamination-pouch.svg",
  "assets/digital-seva/service-cards/abha-health-card.png",
  "assets/digital-seva/service-cards/abha-health-logo.jpg",
  "assets/digital-seva/service-cards/abstract-blue-banner.avif",
  "assets/digital-seva/service-cards/affidavit-legal-document.jpg",
  "assets/digital-seva/service-cards/ayushman-pmjay-logo.png",
  "assets/digital-seva/service-cards/bank-building-coins.jpg",
  "assets/digital-seva/service-cards/bg-cleanup-portrait.svg",
  "assets/digital-seva/service-cards/business-idea-lightbulb.avif",
  "assets/digital-seva/service-cards/bw-laser-print.svg",
  "assets/digital-seva/service-cards/college-building-icon.jpg",
  "assets/digital-seva/service-cards/college-smart-id.jpg",
  "assets/digital-seva/service-cards/colour-inkjet-printer.jpg",
  "assets/digital-seva/service-cards/colour-photocopy.svg",
  "assets/digital-seva/service-cards/computer-workstation.jpg",
  "assets/digital-seva/service-cards/creative-design-desk.jpg",
  "assets/digital-seva/service-cards/csc-jan-seva.jpg",
  "assets/digital-seva/service-cards/custom-rubber-stamp.jpg",
  "assets/digital-seva/service-cards/digital-india-logo.svg",
  "assets/digital-seva/service-cards/document-scanner.svg",
  "assets/digital-seva/service-cards/email-whatsapp-scan.png",
  "assets/digital-seva/service-cards/employee-id-lanyard.jpg",
  "assets/digital-seva/service-cards/epfo-portal.jpg",
  "assets/digital-seva/service-cards/eshram-card.jpg",
  "assets/digital-seva/service-cards/family-portrait-frame.svg",
  "assets/digital-seva/service-cards/fastag-recharge.jpg",
  "assets/digital-seva/service-cards/forex-currency.avif",
  "assets/digital-seva/service-cards/fssai-food-safety.jpg",
  "assets/digital-seva/service-cards/govt-of-india-logo.svg",
  "assets/digital-seva/service-cards/gst-stamp.jpg",
  "assets/digital-seva/service-cards/id-photo-crop.svg",
  "assets/digital-seva/service-cards/income-tax-dept-logo.svg",
  "assets/digital-seva/service-cards/indian-passport.jpg",
  "assets/digital-seva/service-cards/international-air-freight.avif",
  "assets/digital-seva/service-cards/invoice-bill-book.jpg",
  "assets/digital-seva/service-cards/lamination-machine.jpg",
  "assets/digital-seva/service-cards/letterhead-stationery.jpg",
  "assets/digital-seva/service-cards/maharashtra-driving-licence.jpg",
  "assets/digital-seva/service-cards/maharashtra-gazette.jpg",
  "assets/digital-seva/service-cards/membership-pvc-card.jpg",
  "assets/digital-seva/service-cards/non-creamy-layer-certificate.jpg",
  "assets/digital-seva/service-cards/nvsp-voter-portal-logo.svg",
  "assets/digital-seva/service-cards/office-photocopier.jpg",
  "assets/digital-seva/service-cards/official-certificate-pen.jpg",
  "assets/digital-seva/service-cards/online-application-submitted.jpg",
  "assets/digital-seva/service-cards/pan-aadhaar-link.webp",
  "assets/digital-seva/service-cards/pan-card-sample.jpg",
  "assets/digital-seva/service-cards/passport-photo-sheet.jpg",
  "assets/digital-seva/service-cards/photo-collage-grid.svg",
  "assets/digital-seva/service-cards/photo-editing-icon.png",
  "assets/digital-seva/service-cards/photo-restore-basic.svg",
  "assets/digital-seva/service-cards/photo-restore-pro.svg",
  "assets/digital-seva/service-cards/police-verification.png",
  "assets/digital-seva/service-cards/property-tax-home.jpg",
  "assets/digital-seva/service-cards/resume-templates.png",
  "assets/digital-seva/service-cards/senior-citizen-card.jpg",
  "assets/digital-seva/service-cards/spiral-notebooks.jpg",
  "assets/digital-seva/service-cards/student-marksheet-portal.png",
  "assets/digital-seva/service-cards/students-laptops-study.avif",
  "assets/digital-seva/service-cards/tax-calculator-finance.avif",
  "assets/digital-seva/service-cards/thermal-label-printer.jpg",
  "assets/digital-seva/service-cards/udyam-certificate-print.jpg",
  "assets/digital-seva/service-cards/udyam-msme-registration.jpg",
  "assets/digital-seva/service-cards/vehicle-rc-pvc.jpg",
  "assets/digital-seva/service-cards/voter-id-card.jpg"
]);

export const DEFAULT_PRODUCTION_URL = "https://sarathismartsolutions.in";

export function getSiteUrl({ production = false, env = process.env } = {}) {
  let configured = env.SITE_URL?.trim();
  if (!configured && production) {
    configured = DEFAULT_PRODUCTION_URL;
  }
  const url = new URL(configured || "http://127.0.0.1:8080");
  if (
    !["http:", "https:"].includes(url.protocol) ||
    url.username ||
    url.password ||
    url.search ||
    url.hash ||
    url.pathname !== "/"
  ) {
    throw new Error(
      "SITE_URL must be an HTTP(S) origin without a path, credentials, query or fragment."
    );
  }
  if (
    production &&
    (url.protocol !== "https:" ||
      url.hostname === "localhost" ||
      url.hostname.endsWith(".localhost") ||
      url.hostname === "[::1]" ||
      url.hostname.startsWith("127.") ||
      url.hostname === "0.0.0.0")
  ) {
    throw new Error("Production SITE_URL must use HTTPS and a public hostname, not localhost.");
  }
  return url.origin;
}

export function renderPublicText(source, siteUrl, env = process.env) {
  const mapsApiKey = env.GOOGLE_MAPS_API_KEY?.trim() || "";
  if (mapsApiKey && !/^[A-Za-z0-9_-]+$/.test(mapsApiKey)) {
    throw new Error("GOOGLE_MAPS_API_KEY contains invalid characters.");
  }
  const leadEndpointUrl = env.LEAD_ENDPOINT_URL?.trim() || "";
  if (leadEndpointUrl) {
    let parsed;
    try {
      parsed = new URL(leadEndpointUrl);
    } catch {
      throw new Error("LEAD_ENDPOINT_URL must be a valid HTTPS URL.");
    }
    if (parsed.protocol !== "https:") {
      throw new Error("LEAD_ENDPOINT_URL must use HTTPS.");
    }
  }
  const ga4MeasurementId = env.GA4_MEASUREMENT_ID?.trim() || "";
  if (ga4MeasurementId && !/^G-[A-Z0-9]+$/i.test(ga4MeasurementId)) {
    throw new Error("GA4_MEASUREMENT_ID must match G-XXXXXXXXXX format.");
  }
  return source
    .replaceAll("__SITE_URL__", siteUrl)
    .replaceAll("__GOOGLE_MAPS_API_KEY__", mapsApiKey)
    .replaceAll("__LEAD_ENDPOINT_URL__", leadEndpointUrl)
    .replaceAll("__GA4_MEASUREMENT_ID__", ga4MeasurementId);
}
