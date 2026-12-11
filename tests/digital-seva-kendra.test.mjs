import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { PUBLIC_FILES } from "../scripts/site-config.mjs";

test("digital-seva-kendra assets are registered in PUBLIC_FILES", () => {
  for (const page of [
    "digital-seva-kendra.html",
    "digital-seva-kendra-services.html",
    "digital-seva-kendra-print.html",
    "digital-seva-kendra-locations.html",
    "digital-seva-kendra-contact.html"
  ]) {
    assert.ok(PUBLIC_FILES.includes(page), `${page} must be in PUBLIC_FILES`);
  }
  assert.ok(PUBLIC_FILES.includes("digital-seva-kendra.js"));
  assert.ok(PUBLIC_FILES.includes("assets/images/seva-citizen-services.jpg"));
  assert.ok(PUBLIC_FILES.includes("assets/images/seva-business-gst.jpg"));
  assert.ok(PUBLIC_FILES.includes("assets/images/seva-pharmacy-fda.jpg"));
  assert.ok(PUBLIC_FILES.includes("assets/digital-seva/hero-digital-desk.svg"));
  assert.ok(PUBLIC_FILES.includes("assets/digital-seva/fast-print-xerox-pvc.svg"));
});

test("digital-seva-kendra.html contains verified business details and clean metadata", async () => {
  const html = await readFile(new URL("../digital-seva-kendra.html", import.meta.url), "utf8");
  const servicesHtml = await readFile(
    new URL("../digital-seva-kendra-services.html", import.meta.url),
    "utf8"
  );

  // Title and Canonical URL
  assert.match(html, /<title>\s*Sarathi Digital Seva Kendra/);
  assert.match(html, /<link\s+rel="canonical"\s+href="__SITE_URL__\/digital-seva-kendra"/);
  assert.match(
    servicesHtml,
    /<link\s+rel="canonical"\s+href="__SITE_URL__\/digital-seva-kendra-services"/
  );

  // Dedicated JSON-LD without CCTV leak
  assert.match(html, /"name":\s*"Sarathi Digital Seva Kendra"/);
  assert.match(html, /"telephone":\s*"\+918369704457"/);
  assert.match(html, /"email":\s*"sarathidigitalsevakendra@gmail\.com"/);
  assert.match(html, /"postalCode":\s*"401105"/);
  assert.doesNotMatch(html, /AggregateOffer/);
  assert.doesNotMatch(html, /CCTV installation package/);

  // Key categories present in services directory
  assert.match(servicesHtml, /Citizen &amp; Govt/);
  assert.match(servicesHtml, /Business &amp; GST/);
  assert.match(servicesHtml, /Pharmacy &amp; FDA/);
  assert.match(servicesHtml, /Food &amp; FSSAI/);
  assert.match(servicesHtml, /Property &amp; MahaRERA/);
  assert.match(servicesHtml, /E-commerce/);
  assert.match(servicesHtml, /Student &amp; Career/);
  assert.match(servicesHtml, /Design &amp; Growth/);
  assert.match(servicesHtml, /Printing &amp; Xerox/);

  // WhatsApp enquiry links and Phone
  assert.match(html, /https:\/\/wa\.me\/918369704457\?text=/);
  assert.match(html, /href="tel:\+918369704457"/);

  // Bespoke SVG illustrations present and AI showcase section removed
  assert.match(html, /src="assets\/digital-seva\/hero-digital-desk\.svg"/);
  assert.match(html, /src="assets\/digital-seva\/fast-print-xerox-pvc\.svg"/);
  assert.doesNotMatch(servicesHtml, /seva-section--showcase/);

  // Sister division cross-links
  assert.match(html, /href="\/"/);
});

test("Seva canonical URL uses native Cloudflare HTML routing without a rewrite loop", async () => {
  const sitemap = await readFile(new URL("../sitemap.xml", import.meta.url), "utf8");
  for (const routePath of [
    "/digital-seva-kendra",
    "/digital-seva-kendra-services",
    "/digital-seva-kendra-print",
    "/digital-seva-kendra-locations",
    "/digital-seva-kendra-contact"
  ]) {
    assert.match(sitemap, new RegExp(`<loc>__SITE_URL__${routePath}</loc>`));
  }

  const redirects = await readFile(new URL("../_redirects", import.meta.url), "utf8");
  // Cloudflare already serves /digital-seva-kendra from its .html asset.
  // Rewriting to .html triggers canonicalization back to the same clean URL.
  assert.doesNotMatch(redirects, /^\/digital-seva-kendra\s/m);
  const config = JSON.parse(await readFile(new URL("../wrangler.jsonc", import.meta.url), "utf8"));
  assert.equal(config.assets.html_handling ?? "auto-trailing-slash", "auto-trailing-slash");
});

test("homepage links to Digital Seva Kendra", async () => {
  const indexHtml = await readFile(new URL("../index.html", import.meta.url), "utf8");
  assert.match(indexHtml, /href="\/digital-seva-kendra"/);
  assert.match(indexHtml, /Sarathi Digital Seva Kendra/);
});

test("static and operations Seva assets stay synchronized", async () => {
  for (const file of [
    "digital-seva-kendra.html",
    "digital-seva-kendra-services.html",
    "digital-seva-kendra-print.html",
    "digital-seva-kendra-locations.html",
    "digital-seva-kendra-contact.html",
    "digital-seva-kendra.js",
    "styles.css"
  ]) {
    assert.equal(
      await readFile(new URL(`../${file}`, import.meta.url), "utf8"),
      await readFile(new URL(`../operations/public/${file}`, import.meta.url), "utf8"),
      `${file} must be synchronized by npm run generate:seva`
    );
  }
});

test("dedicated Bhayandar East CSC/Aaple Sarkar/utility SEO pages match meta specs and sync", async () => {
  const expectedPages = [
    {
      slug: "maharashtra-certificates",
      title: "Income, Caste & Domicile Certificate | Bhayandar East",
      description:
        "Apply for Income, Caste, Non-Creamy Layer, Domicile & Nationality certificates in Bhayandar East. Complete document scanning, affidavit & printing at Navghar Rd."
    },
    {
      slug: "gazette-affidavit-services",
      title: "Maharashtra Gazette Name Change & Affidavit | Bhayandar East",
      description:
        "Fast Maharashtra Gazette name change, birth/marriage certificate correction & legal affidavits at Sarathi Digital Seva Kendra, Neelkanth Stationery, Bhayandar."
    },
    {
      slug: "property-7-12-records",
      title: "7/12 Extract (Satbara), 8A & Property Card | Bhayandar East",
      description:
        "Get digitally signed 7/12 extract (Satbara), 8A & Maharashtra property card prints instantly at Neelkanth Stationery, Navghar Road, Bhayandar East."
    },
    {
      slug: "rto-driving-license-services",
      title: "Driving License, Learner & RC Transfer | Bhayandar East",
      description:
        "Apply for Learner & Permanent Driving License, DL renewal, address change & RC transfer in Bhayandar East. Includes form filling, slot booking & printouts."
    },
    {
      slug: "health-senior-citizen-cards",
      title: "Ayushman Card, ABHA & Senior Citizen Card | Bhayandar East",
      description:
        "Register for Ayushman Bharat Health Card, ABHA ID & Maharashtra Senior Citizen Card at Sarathi Digital Seva Kendra, Navghar Rd. Instant PVC card printing."
    },
    {
      slug: "pcc-rent-agreement",
      title: "Police Clearance (PCC) & Online Rent Agreement | Bhayandar",
      description:
        "Apply for Maharashtra Police Clearance Certificate (PCC), tenant verification & registered online rent agreement at Neelkanth Stationery, Bhayandar East."
    },
    {
      slug: "pf-epfo-jeevan-pramaan",
      title: "PF Withdrawal, UAN KYC & Jeevan Pramaan | Bhayandar East",
      description:
        "Get help with EPFO PF claim withdrawal, UAN activation, KYC updates & biometric Jeevan Pramaan life certificates in Bhayandar East at Sarathi Digital Seva."
    },
    {
      slug: "utility-ration-irctc",
      title: "Ration Card, Adani Bill Name Change & IRCTC | Bhayandar",
      description:
        "Update Ration Card members, Adani electricity bill name change, Fastag recharge & authorized IRCTC train ticket booking on Navghar Rd, Bhayandar East."
    }
  ];

  const homeHtml = await readFile(new URL("../digital-seva-kendra.html", import.meta.url), "utf8");
  const sitemap = await readFile(new URL("../sitemap.xml", import.meta.url), "utf8");
  const headers = await readFile(new URL("../_headers", import.meta.url), "utf8");

  for (const spec of expectedPages) {
    const filename = `${spec.slug}.html`;
    assert.ok(PUBLIC_FILES.includes(filename), `${filename} must be in PUBLIC_FILES`);
    assert.match(sitemap, new RegExp(`<loc>__SITE_URL__/${spec.slug}</loc>`));
    assert.match(headers, new RegExp(`^/${spec.slug}$`, "m"));
    assert.match(homeHtml, new RegExp(`href="/${spec.slug}"`));

    const htmlContent = await readFile(new URL(`../${filename}`, import.meta.url), "utf8");
    const opsHtmlContent = await readFile(
      new URL(`../operations/public/${filename}`, import.meta.url),
      "utf8"
    );
    assert.equal(htmlContent, opsHtmlContent, `${filename} must stay synced in operations/public`);

    const titleMatch = htmlContent.match(/<title>([\s\S]*?)<\/title>/);
    assert.ok(titleMatch, `${filename} must have <title>`);
    const decodedTitle = titleMatch[1].replace(/\s+/g, " ").replace(/&amp;/g, "&").trim();
    assert.equal(decodedTitle, spec.title);

    const descMatch = htmlContent.match(/<meta\s+name="description"\s+content="([^"]+)"\s*\/>/);
    assert.ok(descMatch, `${filename} must have meta description`);
    const decodedDesc = descMatch[1]
      .replace(/&amp;/g, "&")
      .replace(/&quot;/g, '"')
      .replace(/&#x27;/g, "'");
    assert.equal(decodedDesc, spec.description);

    assert.match(
      htmlContent,
      new RegExp(`<link\\s+rel="canonical"\\s+href="__SITE_URL__/${spec.slug}"\\s*/>`)
    );
    assert.match(htmlContent, /"@type":\s*"LocalBusiness"/);
    assert.match(htmlContent, /"@type":\s*"BreadcrumbList"/);
    assert.match(htmlContent, /"@type":\s*"FAQPage"/);
    assert.match(htmlContent, /https:\/\/wa\.me\/918369704457\?text=/);
    assert.match(htmlContent, /href="tel:\+918369704457"/);
  }
});
