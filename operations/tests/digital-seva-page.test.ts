import test from "node:test";
import assert from "node:assert/strict";
import { GET } from "../src/app/digital-seva-kendra/route";
import { GET as getMaharashtraCertificates } from "../src/app/maharashtra-certificates/route";
import { GET as getGazetteAffidavit } from "../src/app/gazette-affidavit-services/route";
import { GET as getPropertyRecords } from "../src/app/property-7-12-records/route";
import { GET as getRtoDl } from "../src/app/rto-driving-license-services/route";
import { GET as getHealthCards } from "../src/app/health-senior-citizen-cards/route";
import { GET as getPccRent } from "../src/app/pcc-rent-agreement/route";
import { GET as getPfEpfo } from "../src/app/pf-epfo-jeevan-pramaan/route";
import { GET as getUtilityRation } from "../src/app/utility-ration-irctc/route";

test("Seva HTML resolves public metadata independently of the CCTV layout and database", async () => {
  const previous = process.env.PUBLIC_SITE_URL;
  try {
    process.env.PUBLIC_SITE_URL = "https://seva.example";
    const response = await GET();
    assert.match(response.headers.get("content-type") || "", /text\/html/);
    const html = await response.text();
    assert.match(html, /https:\/\/seva\.example\/digital-seva-kendra/);
    assert.doesNotMatch(html, /__SITE_URL__|AggregateOffer/);
    assert.match(html, /"name":\s*"Sarathi Digital Seva Kendra"/);
    for (const bad of [
      "javascript:alert(1)",
      "https://user:pass@example.com",
      "https://example.com/unexpected"
    ]) {
      process.env.PUBLIC_SITE_URL = bad;
      await assert.rejects(GET);
    }
  } finally {
    if (previous === undefined) delete process.env.PUBLIC_SITE_URL;
    else process.env.PUBLIC_SITE_URL = previous;
  }
});

test("all 8 dedicated Digital Seva guide routes resolve HTML with site URL", async () => {
  const previous = process.env.PUBLIC_SITE_URL;
  try {
    process.env.PUBLIC_SITE_URL = "https://seva.example";
    const routes = [
      ["maharashtra-certificates", getMaharashtraCertificates],
      ["gazette-affidavit-services", getGazetteAffidavit],
      ["property-7-12-records", getPropertyRecords],
      ["rto-driving-license-services", getRtoDl],
      ["health-senior-citizen-cards", getHealthCards],
      ["pcc-rent-agreement", getPccRent],
      ["pf-epfo-jeevan-pramaan", getPfEpfo],
      ["utility-ration-irctc", getUtilityRation]
    ] as const;

    for (const [slug, handler] of routes) {
      const response = await handler();
      assert.equal(response.status, 200, `${slug} should return HTTP 200`);
      const html = await response.text();
      assert.match(html, new RegExp(`https://seva\\.example/${slug}`));
      assert.doesNotMatch(html, /__SITE_URL__/);
    }
  } finally {
    if (previous === undefined) delete process.env.PUBLIC_SITE_URL;
    else process.env.PUBLIC_SITE_URL = previous;
  }
});
