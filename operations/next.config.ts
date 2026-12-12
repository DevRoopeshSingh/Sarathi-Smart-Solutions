import type { NextConfig } from "next";
import { fileURLToPath } from "node:url";

const nextConfig: NextConfig = {
  poweredByHeader: false,
  turbopack: { root: fileURLToPath(new URL(".", import.meta.url)) },
  async redirects() {
    return [
      { source: "/index.html", destination: "/", permanent: true },
      { source: "/privacy.html", destination: "/privacy", permanent: true },
      { source: "/terms.html", destination: "/terms", permanent: true },
      { source: "/warranty-policy.html", destination: "/warranty-policy", permanent: true },
      { source: "/amc-policy.html", destination: "/amc-policy", permanent: true },
      { source: "/cancellation-refund.html", destination: "/cancellation-refund", permanent: true },
      { source: "/digital-seva-kendra.html", destination: "/digital-seva-kendra", permanent: true },
      {
        source: "/digital-seva-kendra-services.html",
        destination: "/digital-seva-kendra-services",
        permanent: true
      },
      {
        source: "/digital-seva-kendra-print.html",
        destination: "/digital-seva-kendra-print",
        permanent: true
      },
      {
        source: "/digital-seva-kendra-locations.html",
        destination: "/digital-seva-kendra-locations",
        permanent: true
      },
      {
        source: "/digital-seva-kendra-contact.html",
        destination: "/digital-seva-kendra-contact",
        permanent: true
      },
      {
        source: "/maharashtra-certificates.html",
        destination: "/maharashtra-certificates",
        permanent: true
      },
      {
        source: "/gazette-affidavit-services.html",
        destination: "/gazette-affidavit-services",
        permanent: true
      },
      {
        source: "/property-7-12-records.html",
        destination: "/property-7-12-records",
        permanent: true
      },
      {
        source: "/rto-driving-license-services.html",
        destination: "/rto-driving-license-services",
        permanent: true
      },
      {
        source: "/health-senior-citizen-cards.html",
        destination: "/health-senior-citizen-cards",
        permanent: true
      },
      {
        source: "/pcc-rent-agreement.html",
        destination: "/pcc-rent-agreement",
        permanent: true
      },
      {
        source: "/pf-epfo-jeevan-pramaan.html",
        destination: "/pf-epfo-jeevan-pramaan",
        permanent: true
      },
      {
        source: "/utility-ration-irctc.html",
        destination: "/utility-ration-irctc",
        permanent: true
      },
      {
        source: "/cctv-installation-mira-bhayandar.html",
        destination: "/cctv-installation-mira-bhayandar",
        permanent: true
      },
      {
        source: "/cctv-repair-amc-mira-bhayandar.html",
        destination: "/cctv-repair-amc-mira-bhayandar",
        permanent: true
      },
      {
        source: "/housing-society-cctv-mira-bhayandar.html",
        destination: "/housing-society-cctv-mira-bhayandar",
        permanent: true
      },
      {
        source: "/wifi-networking-mira-bhayandar.html",
        destination: "/wifi-networking-mira-bhayandar",
        permanent: true
      },
      {
        source: "/smart-home-automation-mira-bhayandar.html",
        destination: "/smart-home-automation-mira-bhayandar",
        permanent: true
      },
      { source: "/marketing-kit.html", destination: "/marketing-kit", permanent: true }
    ];
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "SAMEORIGIN" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" }
        ]
      },
      {
        source: "/admin/:path*",
        headers: [
          { key: "X-Robots-Tag", value: "noindex, nofollow, noarchive" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "no-referrer" },
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" }
        ]
      },
      {
        source: "/api/:path*",
        headers: [
          { key: "X-Robots-Tag", value: "noindex, nofollow, noarchive" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "no-referrer" }
        ]
      }
    ];
  }
};

export default nextConfig;
