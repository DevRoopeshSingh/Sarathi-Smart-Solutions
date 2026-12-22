#!/usr/bin/env python3
"""
Generate digital-seva-kendra.html from Sarathi_Master_Service_Pricing_Catalogue.xlsx data.
Produces an accessible, high-performance, mobile-optimized experience with Service Finder,
Popular Services, Category Navigation, Service Detail Modals, Document Checklists,
WhatsApp enquiry preparation and staff-assisted status enquiries.
"""

import json
import html
import urllib.parse
import os
import subprocess
from pathlib import Path

os.chdir(Path(__file__).resolve().parent.parent)

with open('docs/extracted_services.json') as f:
    services_by_cat = json.load(f)

with open('docs/extracted_packages.json') as f:
    packages_raw = json.load(f)

with open('docs/seva_enrichment.json', encoding='utf-8') as f:
    seva_enrichment = json.load(f)

typical_time_by_id = seva_enrichment.get("typicalTimeById", {})
keywords_by_id = seva_enrichment.get("keywordsById", {})

CATEGORY_META = {
    "Government & Citizen Services": {
        "slug": "citizen",
        "short_name": "Citizen & Govt",
        "icon": "citizen",
        "color": "#61d7ff"
    },
    "Business Registration & Compliance": {
        "slug": "business",
        "short_name": "Business & GST",
        "icon": "business",
        "color": "#ffc928"
    },
    "Pharmacy & Healthcare": {
        "slug": "pharmacy",
        "short_name": "Pharmacy & FDA",
        "icon": "pharmacy",
        "color": "#71e5b0"
    },
    "Food, Restaurant & Hospitality": {
        "slug": "food",
        "short_name": "Food & FSSAI",
        "icon": "food",
        "color": "#ff9f43"
    },
    "Property & Real Estate": {
        "slug": "property",
        "short_name": "Property & MahaRERA",
        "icon": "property",
        "color": "#ee5253"
    },
    "E-commerce & Import-Export": {
        "slug": "ecommerce",
        "short_name": "E-commerce & Sellers",
        "icon": "ecommerce",
        "color": "#a29bfe"
    },
    "Student & Career Services": {
        "slug": "student",
        "short_name": "Student & Career",
        "icon": "student",
        "color": "#54a0ff"
    },
    "Design & Business Growth": {
        "slug": "design",
        "short_name": "Design & Branding",
        "icon": "design",
        "color": "#fd79a8"
    },
    "Printing, Photo & Office Services": {
        "slug": "printing",
        "short_name": "Printing & Xerox",
        "icon": "printing",
        "color": "#00d2d3"
    }
}

# Filter out Sarathi Smart Solutions internal installation category
seva_categories = [cat for cat in services_by_cat.keys() if cat in CATEGORY_META]
total_services_count = sum(len(services_by_cat[cat]) for cat in seva_categories)

# Digital Seva Packages (exclude smart solutions labour packages)
seva_packages = []
for p in packages_raw[1:]:
    pkg_name = p[0]
    segment = p[1]
    price = p[2]
    inclusions = p[6]
    conditions = p[7] if len(p) > 7 else ""
    if "Smart Solutions" not in segment and "CCTV" not in pkg_name and "Small Office Connectivity" not in pkg_name:
        seva_packages.append({
            "name": pkg_name,
            "segment": segment,
            "price": price,
            "inclusions": inclusions,
            "conditions": conditions
        })

print(f"Total Digital Seva Services: {total_services_count}")
print(f"Total Digital Seva Packages: {len(seva_packages)}")

# Flattened full services dataset for client-side JavaScript embedding
all_services_data = []
services_by_id = {}

for cat in seva_categories:
    meta = CATEGORY_META[cat]
    for s in services_by_cat[cat]:
        svc_obj = {
            "id": str(s["id"]),
            "name": s["name"],
            "category": cat,
            "category_slug": meta["slug"],
            "category_name": meta["short_name"],
            "charge": s["charge"],
            "price_type": s.get("price_type") or "Fixed",
            "official_fee": s.get("official_fee") or "Extra at actual",
            "turnaround": "Timing confirmed after review" if s.get("turnaround") == "Same day / depends on portal" else (s.get("turnaround") or "Timing confirmed after review"),
            "documents": s.get("documents") or "Standard ID / Address Proof",
            "notes": s.get("notes") or "",
            "source": s.get("source") or "",
            "image": s.get("image") or "",
            "image_alt": s.get("image_alt") or "",
        }
        all_services_data.append(svc_obj)
        services_by_id[str(s["id"])] = svc_obj

# Compact service payload for client search/modals (omit unused fields like packages/image/source)
client_services_data = []
for s in all_services_data:
    item = {
        k: s[k]
        for k in (
            "id",
            "name",
            "category",
            "category_slug",
            "category_name",
            "charge",
            "price_type",
            "official_fee",
            "turnaround",
            "documents",
            "notes",
        )
    }
    if item["turnaround"] == "Timing confirmed after review" and item["id"] in typical_time_by_id:
        item["typicalTime"] = typical_time_by_id[item["id"]]
    item["keywords"] = keywords_by_id.get(item["id"], [])
    client_services_data.append(item)

full_seva_dataset = {
    "localBusiness": seva_enrichment["localBusiness"],
    "services": client_services_data,
    "faqs": seva_enrichment["faqs"],
}

Path("docs/services.json").write_text(
    json.dumps(full_seva_dataset, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)

# WhatsApp SVG path icon
WA_SVG = '<svg class="wa-brand-svg" viewBox="0 0 24 24" aria-hidden="true" width="18" height="18" fill="currentColor"><path d="M12.031 2c-5.516 0-9.969 4.453-9.969 9.969 0 1.766.469 3.484 1.344 5l-1.406 5.156 5.281-1.375c1.469.797 3.109 1.219 4.75 1.219 5.516 0 9.969-4.453 9.969-9.969S17.547 2 12.031 2zm5.813 14.125c-.25.703-1.438 1.344-2 1.422-.516.078-1.156.109-1.875-.125-.438-.141-.984-.328-1.688-.641-2.969-1.281-4.906-4.281-5.047-4.469-.141-.188-1.203-1.609-1.203-3.063s.766-2.172 1.031-2.469c.266-.297.578-.375.781-.375.188 0 .391 0 .563.016.188.016.438-.078.688.516.25.609.859 2.094.938 2.25.078.156.125.328.016.531-.094.203-.156.328-.313.5-.156.172-.313.391-.453.516-.156.156-.313.328-.141.641.172.313.781 1.281 1.672 2.078 1.156 1.031 2.125 1.344 2.438 1.5.313.156.484.125.672-.078.188-.203.781-.906.984-1.219.203-.313.406-.266.688-.156.281.109 1.797.844 2.109 1s.516.234.594.359c.078.125.078.734-.172 1.438z"/></svg>'

CATEGORY_THEMES = {
    "citizen": ("#EFF6FF", "#DBEAFE", "#1D4ED8", "#1E3A8A"),
    "business": ("#FFF7ED", "#FFEDD5", "#EA580C", "#9A3412"),
    "pharmacy": ("#ECFDF5", "#D1FAE5", "#059669", "#065F46"),
    "food": ("#FEFCE8", "#FEF08A", "#CA8A04", "#854D0E"),
    "property": ("#EEF2FF", "#E0E7FF", "#4F46E5", "#3730A3"),
    "ecommerce": ("#F5F3FF", "#EDE9FE", "#7C3AED", "#5B21B6"),
    "student": ("#F0F9FF", "#E0F2FE", "#0284C7", "#075985"),
    "design": ("#FFF1F2", "#FFE4E6", "#E11D48", "#9F1239"),
    "printing": ("#ECFEFF", "#CFFAFE", "#0891B2", "#155E75"),
}

POPULAR_THUMB_LABELS = {
    "1": ("SAMPLE PAN CARD", "Application & KYC Check"),
    "4": ("PAN + AADHAAR LINK", "Status & Portal Assistance"),
    "6": ("AADHAAR GUIDANCE", "Appointment & Doc Review"),
    "31": ("UDYAM MSME", "NIC Code & Filing Guide"),
    "33": ("SHOP ACT / GUMASTA", "Maharashtra Intimation"),
    "35": ("GST REGISTRATION", "Business Tax Filing Pack"),
    "68": ("FSSAI FOOD SAFETY", "FoSCoS Application Prep"),
    "99": ("FYJC ADMISSION", "11th Online Form & List"),
}

def _thumb_scene(cat_slug, accent, bg1):
    scenes = {
        "citizen": f'<rect x="28" y="49" width="28" height="32" rx="6" fill="{bg1}"/><circle cx="42" cy="60" r="5" fill="{accent}" fill-opacity="0.75"/><path d="M34 74c1.5-4 14.5-4 16 0" fill="{accent}" fill-opacity="0.75"/>',
        "business": f'<rect x="28" y="49" width="28" height="32" rx="6" fill="{bg1}"/><path d="M33 74V57l9-4 9 4v17M38 74v-6h8v6" stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        "pharmacy": f'<rect x="28" y="49" width="28" height="32" rx="6" fill="{bg1}"/><path d="M42 57v16M34 65h16" stroke="{accent}" stroke-width="2.6" stroke-linecap="round"/>',
        "food": f'<rect x="28" y="49" width="28" height="32" rx="6" fill="{bg1}"/><path d="M33 70h18a9 9 0 0 0-18 0zM42 61v-3M31 74h22" stroke="{accent}" stroke-width="1.8" stroke-linecap="round"/>',
        "property": f'<rect x="28" y="49" width="28" height="32" rx="6" fill="{bg1}"/><path d="M32 64l10-8 10 8M35 62v12h14V62" stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        "ecommerce": f'<rect x="28" y="49" width="28" height="32" rx="6" fill="{bg1}"/><path d="M32 58h3l2.5 10h9.5l2-7H36" stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><circle cx="39" cy="73" r="1.6" fill="{accent}"/><circle cx="47" cy="73" r="1.6" fill="{accent}"/>',
        "student": f'<rect x="28" y="49" width="28" height="32" rx="6" fill="{bg1}"/><path d="M42 56l-10 5 10 5 10-5-10-5zM36 64v5c0 2 3 3 6 3s6-1 6-3v-5" stroke="{accent}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
        "design": f'<rect x="28" y="49" width="28" height="32" rx="6" fill="{bg1}"/><path d="M42 56l2.5 4.8 5.2.8-3.8 3.6.9 5.2-4.8-2.5-4.8 2.5.9-5.2-3.8-3.6 5.2-.8L42 56z" stroke="{accent}" stroke-width="1.6" stroke-linejoin="round"/>',
        "printing": f'<rect x="28" y="49" width="28" height="32" rx="6" fill="{bg1}"/><path d="M36 60v-4h12v4M36 70h-2a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2h-2" stroke="{accent}" stroke-width="1.6"/><rect x="36" y="67" width="12" height="6" rx="1" fill="#FFFFFF" stroke="{accent}" stroke-width="1.4"/>',
    }
    return scenes.get(cat_slug, scenes["citizen"])

def render_card_thumb(svc_id, cat_slug, cat_short, charge, image_src="", image_alt=""):
    if image_src:
        alt_text = image_alt or f"{cat_short} service visual"
        return (
            f'<div class="seva-card-thumb seva-card-thumb--photo" data-image-placeholder>'
            f'<img src="{html.escape(image_src)}" alt="{html.escape(alt_text)}" '
            f'width="320" height="180" loading="lazy" decoding="async" />'
            f'</div>'
        )
    bg1, bg2, accent, dark = CATEGORY_THEMES.get(cat_slug, ("#EFF6FF", "#DBEAFE", "#1D4ED8", "#1E3A8A"))
    badge_title, badge_sub = POPULAR_THUMB_LABELS.get(str(svc_id), (cat_short.upper(), "Guided Documentation"))
    scene_svg = _thumb_scene(cat_slug, accent, bg1)
    return (
        f'<div class="seva-card-thumb" aria-hidden="true">'
        f'<svg viewBox="0 0 320 128" width="320" height="128" fill="none">'
        f'<defs><linearGradient id="tg-{svc_id}" x1="0" y1="0" x2="320" y2="128" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="{bg1}"/><stop offset="100%" stop-color="{bg2}"/></linearGradient></defs>'
        f'<rect width="320" height="128" rx="10" fill="url(#tg-{svc_id})"/>'
        f'<circle cx="290" cy="24" r="36" fill="{accent}" fill-opacity="0.1"/>'
        f'<rect x="18" y="18" width="204" height="92" rx="10" fill="#FFFFFF" stroke="{accent}" stroke-opacity="0.25" stroke-width="1.2"/>'
        f'<rect x="18" y="18" width="204" height="22" rx="10" fill="{accent}"/>'
        f'<rect x="18" y="30" width="204" height="10" fill="{accent}"/>'
        f'<text x="28" y="33" fill="#FFFFFF" font-family="Manrope,sans-serif" font-size="9" font-weight="800">{html.escape(badge_title[:24])}</text>'
        f'{scene_svg}'
        f'<text x="64" y="61" fill="#0F172A" font-family="Manrope,sans-serif" font-size="9.5" font-weight="800">{html.escape(badge_sub[:24])}</text>'
        f'<rect x="64" y="70" width="118" height="5" rx="2.5" fill="#CBD5E1"/>'
        f'<rect x="64" y="81" width="88" height="5" rx="2.5" fill="#E2E8F0"/>'
        f'<rect x="234" y="28" width="68" height="72" rx="10" fill="#FFFFFF" stroke="{accent}" stroke-opacity="0.22" stroke-width="1.2"/>'
        f'<text x="268" y="58" text-anchor="middle" fill="{dark}" font-family="Manrope,sans-serif" font-size="14" font-weight="800">₹{html.escape(str(charge))}</text>'
        f'<text x="268" y="73" text-anchor="middle" fill="#64748B" font-family="Manrope,sans-serif" font-size="7.5" font-weight="700">EXAMPLE PREVIEW</text>'
        f'<rect x="246" y="82" width="44" height="8" rx="4" fill="{bg2}"/>'
        f'</svg>'
        f'</div>'
    )

# "Services at a Glance" & Popular Cards uniform 20x20 SVG icons for all 9 verticals
CATEGORY_ICONS = {
    "citizen": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/><circle cx="9" cy="11.5" r="2.2"/><path d="M14 10h4M14 14h4M6.5 16c.8-1.4 4.2-1.4 5 0"/></svg>',
    "business": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18M5 21V7l7-4 7 4v14M9 9v1M15 9v1M9 13v1M15 13v1M10 21v-4h4v4"/></svg>',
    "pharmacy": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8v8M8 12h8"/></svg>',
    "food": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 15h16a8 8 0 0 0-16 0zM12 7V5M2 18h20"/></svg>',
    "property": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10.5L12 3l9 7.5M5 9.5V20h14V9.5M9.5 20v-5.5h5V20"/></svg>',
    "ecommerce": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="20" r="1.5"/><circle cx="17" cy="20" r="1.5"/><path d="M3 4h2l2.4 11.2a1 1 0 0 0 1 .8h8.8a1 1 0 0 0 1-.8L20 8H6"/></svg>',
    "student": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3L2 8.5l10 5.5 10-5.5L12 3z"/><path d="M6 11v5c0 2 2.7 3.5 6 3.5s6-1.5 6-3.5v-5M22 9v6"/></svg>',
    "design": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l2.2 4.5L19 8.2l-3.5 3.4.8 4.9-4.3-2.3-4.3 2.3.8-4.9L5 8.2l4.8-.7L12 3z"/><path d="M7 20h10"/></svg>',
    "printing": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9V4h12v5M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="6" rx="1"/></svg>',
}
glance_cards_html = []
for cat_name in seva_categories:
    meta = CATEGORY_META[cat_name]
    cat_count = len(services_by_cat[cat_name])
    cat_icon = CATEGORY_ICONS.get(meta["slug"], "📄")
    glance_cards_html.append(
        f"""<button type="button" class="seva-glance-card" data-glance-cat="{meta['slug']}" style="--cat-accent: {meta['color']}">
              <span class="seva-glance-icon" aria-hidden="true">{cat_icon}</span>
              <span class="seva-glance-meta">
                <span class="seva-glance-name">{html.escape(meta['short_name'])}</span>
                <span class="seva-glance-count">{cat_count} services</span>
              </span>
            </button>"""
    )

# Curated Popular Services (Top 8 most requested in Mira-Bhayandar)
POPULAR_IDS = ["1", "4", "6", "31", "33", "35", "68", "99"]
DESK_WA_NUMBER = "918369704457"
PRINT_WA_NUMBER = "919372148452"

def is_print_service(svc_id, cat_slug):
    return cat_slug == "printing" or str(svc_id) == "7"

popular_cards_html = []
for pid in POPULAR_IDS:
    if pid in services_by_id:
        svc = services_by_id[pid]
        wa_num = PRINT_WA_NUMBER if is_print_service(svc['id'], svc['category_slug']) else DESK_WA_NUMBER
        wa_text = f"Hello Sarathi Digital Seva Kendra, I would like to enquire about: {svc['name']} (Estimated charge: ₹{svc['charge']}). What documents are needed?"
        wa_encoded = urllib.parse.quote(wa_text)
        wa_url = f"https://wa.me/{wa_num}?text={wa_encoded}"
        charge_num = svc['charge'].replace(",", "")

        doc_snippet = html.escape(svc['documents'][:85] + ("..." if len(svc['documents']) > 85 else ""))
        cat_icon_svg = CATEGORY_ICONS.get(svc['category_slug'], "")
        thumb_html = render_card_thumb(
            svc['id'],
            svc['category_slug'],
            svc['category_name'],
            svc['charge'],
            svc.get('image', ''),
            svc.get('image_alt', ''),
        )
        fee_prefix = "Print &amp; finish note" if is_print_service(svc['id'], svc['category_slug']) else "Government / statutory fee"
        docs_label = "Files needed:" if is_print_service(svc['id'], svc['category_slug']) else "Required:"

        pcard = f"""          <article class="seva-popular-card" data-category="{svc['category_slug']}" data-id="{svc['id']}">
            <div class="seva-popular-badge-row">
              <span class="seva-category-pill seva-pill--{svc['category_slug']}">{cat_icon_svg}<span>{html.escape(svc['category_name'])}</span></span>
              <span class="seva-turnaround-badge">{html.escape(svc['turnaround'])}</span>
            </div>
            <h3 class="seva-popular-title">{html.escape(svc['name'])}</h3>
            {thumb_html}
            <div class="seva-price-box">
              <span class="seva-price-amount">₹{svc['charge']}</span>
              <span class="seva-price-type">({html.escape(svc['price_type'])})</span>
            </div>
            <p class="seva-statutory-note">{fee_prefix}: {html.escape(svc["official_fee"])}</p>
            <div class="seva-docs-box">
              <span class="seva-docs-label">{docs_label}</span>
              <span class="seva-docs-content">{doc_snippet}</span>
            </div>
            <div class="seva-card-actions">
              <button type="button" class="button button--ghost seva-btn-details" data-service-id="{svc['id']}">
                <span>View Checklist</span>
              </button>
              <a class="button seva-card-wa" href="{wa_url}" target="_blank" rel="noopener noreferrer" aria-label="Enquire about {html.escape(svc['name'])} on WhatsApp">
                {WA_SVG}
                <span>Enquire</span>
              </a>
            </div>
          </article>"""
        popular_cards_html.append(pcard)

# Generate master service directory cards HTML
service_cards_html = []
print_cards_html = []
for cat in seva_categories:
    meta = CATEGORY_META[cat]
    for s in services_by_cat[cat]:
        svc_name = s["name"]
        charge = str(s["charge"])
        charge_num = charge.replace(",", "")
        price_type = s.get("price_type") or "Fixed"
        turnaround = services_by_id[str(s["id"])]["turnaround"]
        docs = s.get("documents") or "Standard ID / Address Proof"
        notes = s.get("notes") or ""

        is_print = is_print_service(s["id"], meta["slug"])
        wa_num = PRINT_WA_NUMBER if is_print else DESK_WA_NUMBER
        if is_print:
            wa_text = f"Hello Sarathi Print & PVC Desk, I would like to send files for: {svc_name} (Estimated rate: ₹{charge})."
        else:
            wa_text = f"Hello Sarathi Digital Seva Kendra, I would like to enquire about: {svc_name} (Estimated charge: ₹{charge}). What documents are needed?"
        wa_encoded = urllib.parse.quote(wa_text)
        wa_url = f"https://wa.me/{wa_num}?text={wa_encoded}"
        fee_prefix = "Print &amp; finish note" if is_print else "Government / statutory fee"
        docs_label = "Files needed:" if is_print else "Required:"

        charge_display = f"₹{charge}"
        if price_type and price_type.lower() != "fixed":
            price_sub = f"({price_type})"
        else:
            price_sub = "(Assistance fee)"

        doc_snippet = html.escape(docs[:80] + ("..." if len(docs) > 80 else ""))
        cat_icon_svg = CATEGORY_ICONS.get(meta["slug"], "")
        thumb_html = render_card_thumb(
            s["id"],
            meta["slug"],
            meta["short_name"],
            charge,
            s.get("image", ""),
            s.get("image_alt", ""),
        )

        card = f"""          <article class="seva-service-card" data-id="{s['id']}" data-category="{meta['slug']}" data-name="{html.escape(svc_name.lower())}" data-charge="{charge_num}" data-turnaround="{html.escape(turnaround.lower())}" data-price-type="{html.escape(price_type.lower())}">
            <div class="seva-card-top">
              <span class="seva-category-pill seva-pill--{meta['slug']}">{cat_icon_svg}<span>{html.escape(meta['short_name'])}</span></span>
              <span class="seva-turnaround-badge">{html.escape(turnaround)}</span>
            </div>
            <h3 class="seva-service-title">{html.escape(svc_name)}</h3>
            {thumb_html}
            <div class="seva-price-box">
              <span class="seva-price-amount">{charge_display}</span>
              <span class="seva-price-type">{price_sub}</span>
            </div>
            <p class="seva-statutory-note">{fee_prefix}: {html.escape(s.get("official_fee") or "Extra at actual")}</p>
            <div class="seva-docs-box">
              <span class="seva-docs-label">{docs_label}</span>
              <span class="seva-docs-content">{doc_snippet}</span>
            </div>
            <div class="seva-card-actions">
              <button type="button" class="button button--ghost seva-btn-details" data-service-id="{s['id']}" aria-label="View requirements and details for {html.escape(svc_name)}">
                <span>View Checklist</span>
              </button>
              <a class="button seva-card-wa" href="{wa_url}" target="_blank" rel="noopener noreferrer" aria-label="Enquire about {html.escape(svc_name)} on WhatsApp">
                {WA_SVG}
                <span>Enquire</span>
              </a>
            </div>
          </article>"""
        service_cards_html.append(card)
        if meta["slug"] == "printing":
            print_cards_html.append(card)

def pkg_group_for(segment, name):
    text = f"{segment} {name}".lower()
    if any(k in text for k in ("medical", "pharmacy", "restaurant", "cloud kitchen", "fssai")):
        return "food-pharma"
    if any(k in text for k in ("real estate", "import export", "online seller", "e-commerce")):
        return "property-trade"
    if any(k in text for k in ("career", "student")):
        return "career"
    return "business"

# Generate packages HTML
package_cards_html = []
for idx, pkg in enumerate(seva_packages):
    pkg_name = pkg["name"]
    price = pkg["price"]
    segment = pkg["segment"]
    inclusions = [item.strip() for item in pkg["inclusions"].split("+") if item.strip()]
    conditions = pkg["conditions"]
    pkg_group = pkg_group_for(segment, pkg_name)
    is_featured = pkg_name in ("New Medical Store Setup", "Small Business Launch", "Restaurant Startup")

    inclusions_items = "".join(f"<li>{html.escape(item)}</li>" for item in inclusions)

    wa_text = f"Hello Sarathi Digital Seva Kendra, I would like to enquire about the package: {pkg_name} (₹{price}). Please share procedure and document checklist."
    wa_encoded = urllib.parse.quote(wa_text)
    wa_url = f"https://wa.me/918369704457?text={wa_encoded}"

    featured_cls = " seva-package-card--featured" if is_featured else ""
    pkg_card = f"""          <article class="seva-package-card{featured_cls}" data-pkg-group="{pkg_group}">
            <div class="seva-pkg-header">
              <div class="seva-pkg-meta-row">
                <span class="seva-pkg-tag">{html.escape(segment)}</span>
                <span class="seva-pkg-count">{len(inclusions)} items</span>
              </div>
              <h3 class="seva-pkg-title">{html.escape(pkg_name)}</h3>
              <div class="seva-pkg-price-row">
                <span class="seva-pkg-price">₹{price}</span>
                <span class="seva-pkg-note">Bundled assistance fee</span>
              </div>
            </div>
            <div class="seva-pkg-body">
              <p class="seva-pkg-inc-label">Included in this bundle:</p>
              <ul class="seva-pkg-inclusions">
                {inclusions_items}
              </ul>
              {f'<p class="seva-pkg-conditions"><strong>Note:</strong> {html.escape(conditions)}</p>' if conditions else ''}
            </div>
            <div class="seva-pkg-footer">
              <a class="button seva-pkg-btn" href="{wa_url}" target="_blank" rel="noopener noreferrer">
                {WA_SVG}
                <span>Enquire This Package</span>
              </a>
            </div>
          </article>"""
    package_cards_html.append(pkg_card)

# Generate select options for the Request Service Form
service_select_options_html = []
for cat in seva_categories:
    meta = CATEGORY_META[cat]
    group_options = []
    for s in services_by_cat[cat]:
        group_options.append(f'<option value="{s["id"]}">{html.escape(s["name"])} (₹{s["charge"]})</option>')
    service_select_options_html.append(f'<optgroup label="{html.escape(meta["short_name"])}">{"".join(group_options)}</optgroup>')

# Compact JSON dataset for script tag (safely escaped for HTML embedding)
json_dataset_str = json.dumps(
    full_seva_dataset,
    ensure_ascii=False,
    separators=(",", ":"),
).replace("</", "<\\/")

def render_head(title, description, keywords, canonical_path, og_title, og_description, extra_schema_json=""):
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="theme-color" content="#1e3a8a" />
    <meta name="robots" content="index, follow, max-image-preview:large" />
    <meta name="description" content="{html.escape(description)}" />
    <meta name="keywords" content="{html.escape(keywords)}" />
    <title>{html.escape(title)}</title>

    <link rel="canonical" href="__SITE_URL__{canonical_path}" />

    <!-- Open Graph / Facebook -->
    <meta property="og:type" content="website" />
    <meta property="og:url" content="__SITE_URL__{canonical_path}" />
    <meta property="og:title" content="{html.escape(og_title)}" />
    <meta property="og:description" content="{html.escape(og_description)}" />
    <meta property="og:site_name" content="Sarathi Digital Seva Kendra" />
    <meta property="og:locale" content="en_IN" />
    <meta property="og:image" content="__SITE_URL__/assets/images/seva-citizen-services.jpg" />
    <meta property="og:image:type" content="image/jpeg" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="896" />
    <meta property="og:image:alt" content="Illustrative digital service assistance with documents and a computer" />

    <!-- Twitter -->
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="{html.escape(og_title)}" />
    <meta name="twitter:description" content="{html.escape(og_description)}" />
    <meta name="twitter:image" content="__SITE_URL__/assets/images/seva-citizen-services.jpg" />
    <meta name="twitter:image:alt" content="Illustrative digital service assistance with documents and a computer" />

    <!-- Favicons -->
    <link rel="icon" type="image/png" sizes="32x32" href="01_icon_primary.png" />
    <link rel="apple-touch-icon" sizes="256x256" href="01_icon_primary.png" />

    <link rel="stylesheet" href="styles.css" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&display=swap" rel="stylesheet" />

    <!-- Structured Data (JSON-LD) specifically for Sarathi Digital Seva Kendra -->
    <script type="application/ld+json">
      {{
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": "Sarathi Digital Seva Kendra",
        "alternateName": ["Sarathi Seva Kendra", "Sarathi Digital Centre", "Sarathi Digital Seva Kendra inside Neelkanth Stationery"],
        "description": "Digital facilitation centre operating inside Neelkanth Stationery in Bhayander East offering PAN, Aadhaar guidance, Udyam MSME, GST, Gumasta Shop Act, FSSAI, MahaRERA, drug licence assistance, student forms, and on-the-spot printing, lamination, PVC cards & rubber stamps.",
        "image": "__SITE_URL__/assets/images/seva-citizen-services.jpg",
        "logo": "__SITE_URL__/01_icon_primary.png",
        "telephone": "+918369704457",
        "email": "sarathidigitalsevakendra@gmail.com",
        "url": "__SITE_URL__{canonical_path}",
        "mainEntityOfPage": "__SITE_URL__{canonical_path}",
        "address": {{
          "@type": "PostalAddress",
          "streetAddress": "Shop No. 14, Rashmi Laxmi, Subbalaxmi Sadan, Inside Neelkanth Stationery, Navghar Road, Chandan Park, Bhayander East",
          "addressLocality": "Mira-Bhayandar, Thane",
          "addressRegion": "Maharashtra",
          "postalCode": "401105",
          "addressCountry": "IN"
        }},
        "containedInPlace": {{
          "@type": "LocalBusiness",
          "name": "Neelkanth Stationery",
          "telephone": "+919372148452",
          "openingHours": "Mo-Sa 09:00-22:00",
          "address": {{
            "@type": "PostalAddress",
            "streetAddress": "Shop No. 14, Rashmi Laxmi, Subbalaxmi Sadan, Navghar Road, Chandan Park, Bhayander East",
            "addressLocality": "Mira-Bhayandar, Thane",
            "addressRegion": "Maharashtra",
            "postalCode": "401105",
            "addressCountry": "IN"
          }}
        }},
        "geo": {{
          "@type": "GeoCoordinates",
          "latitude": 19.3032,
          "longitude": 72.8576
        }},
        "hasMap": "https://share.google/iWIPNvJLy2FVB1wBf",
        "sameAs": [
          "https://share.google/iWIPNvJLy2FVB1wBf"
        ],
        "openingHoursSpecification": [
          {{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            "opens": "09:30",
            "closes": "20:30"
          }}
        ],
        "priceRange": "₹",
        "paymentAccepted": "Cash, UPI, Credit Card, Debit Card",
        "currenciesAccepted": "INR",
        "areaServed": [
          "Bhayander East",
          "Navghar Road",
          "Chandan Park",
          "Indralok",
          "Jesal Park",
          "Bhayander West",
          "Mira Road",
          "Thane",
          "Dahisar",
          "Borivali",
          "Mumbai MMR"
        ]
      }}
    </script>
    {extra_schema_json}
  </head>"""

def render_header(active_nav):
    def nav_attr(key):
        return ' aria-current="page"' if active_nav == key else ""

    return f"""  <body class="seva-body">
    <a class="skip-link" href="#main-content">Skip to main content</a>

    <!-- Main Navigation Header (Sticky on Scroll) -->
    <div class="seva-header-sticky">
      <header class="site-header">
        <a class="brand" href="/digital-seva-kendra" aria-label="Sarathi Digital Seva Kendra home">
          <img
            class="brand-logo brand-logo--seva"
            src="01_icon_primary.png"
            alt="Sarathi Digital Seva Kendra emblem"
            width="48"
            height="48"
            fetchpriority="high"
          />
          <span class="brand-copy">
            <strong>Sarathi</strong>
            <small class="seva-brand-tagline">Digital Seva Kendra</small>
          </span>
        </a>
        <span class="division-line">Citizen Services <i></i> Business Compliance <i></i> Digital Growth</span>
        <nav class="header-nav" aria-label="Main navigation">
          <a class="header-link" href="/digital-seva-kendra"{nav_attr("home")}>Home</a>
          <a class="header-link" href="/digital-seva-kendra-services"{nav_attr("services")}>Services ({total_services_count})</a>
          <a class="header-link" href="/digital-seva-kendra-services#packages">Packages</a>
          <a class="header-link" href="/digital-seva-kendra-print"{nav_attr("print")}>Print &amp; PVC</a>
          <a class="header-link" href="/digital-seva-kendra-locations"{nav_attr("locations")}>Locations</a>
          <a class="header-link" href="/digital-seva-kendra-contact"{nav_attr("contact")}>Enquiry &amp; FAQ</a>
          <a class="header-link header-link--division" href="/" title="Switch to Sarathi Smart Solutions CCTV &amp; Security">Smart Solutions</a>
        </nav>
        <details class="seva-mobile-menu" id="seva-mobile-menu">
          <summary aria-label="Open section navigation" aria-expanded="false" aria-controls="seva-mobile-nav">Menu</summary>
          <nav id="seva-mobile-nav" aria-label="Mobile section navigation">
            <a href="/digital-seva-kendra"{nav_attr("home")}>Home &amp; Popular</a>
            <a href="/digital-seva-kendra-services"{nav_attr("services")}>Services ({total_services_count})</a>
            <a href="/digital-seva-kendra-services#packages">Startup Packages</a>
            <a href="/digital-seva-kendra-print"{nav_attr("print")}>Xerox / Print &amp; PVC</a>
            <a href="/digital-seva-kendra-locations"{nav_attr("locations")}>Locations &amp; Guides</a>
            <a href="/digital-seva-kendra-contact#request-track"{nav_attr("contact")}>Enquiry &amp; Status</a>
            <a href="/digital-seva-kendra-contact#faq">FAQ &amp; Contact</a>
            <a href="/">Sarathi Smart Solutions</a>
          </nav>
        </details>
        <div class="header-actions">
          <a class="button button--ghost header-phone-btn" href="tel:+918369704457" aria-label="Call Sarathi Digital Seva Kendra">
            <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
            <span>Call Now</span>
          </a>
          <a class="button button--primary header-cta" href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra,%20I%20would%20like%20to%20enquire%20about%20your%20services" target="_blank" rel="noopener noreferrer" aria-label="Chat with Sarathi Digital Seva Kendra on WhatsApp">
            {WA_SVG}
            <span>WhatsApp</span>
          </a>
        </div>
      </header>
    </div>

    <main id="main-content">"""

sections_bundle_html = f"""
      <!-- SECTION:hero -->
      <section class="seva-hero" aria-labelledby="hero-title">
        <div class="hero-glow glow-one" aria-hidden="true"></div>
        <div class="hero-glow glow-two" aria-hidden="true"></div>

        <div class="seva-hero-content">
          <div class="seva-hero-split">
            <div class="seva-hero-left">
              <h1 id="hero-title" class="seva-hero-title">
                Fast, Reliable &amp; Transparent <br />
                <span class="seva-hero-accent">Digital &amp; Government Services in Bhayander East</span>
              </h1>

              <p class="seva-hero-desc">
                Fast 24–48 hr assistance for Gumasta, FSSAI, PAN, Passport &amp; GST filings (subject to authority verification)—paired with on-the-spot scanning, printing, lamination &amp; stationery right inside <strong>Neelkanth Stationery</strong>, Navghar Road.
              </p>

              <!-- Integrated Hero Service Finder Widget -->
              <form class="seva-hero-finder" action="/digital-seva-kendra-services" method="get" role="search" aria-label="Service Finder">
                <div class="seva-hero-finder-header">
                  <span class="seva-finder-label">Instant Service &amp; Document Finder</span>
                  <span class="seva-finder-count">{total_services_count} services</span>
                </div>

                <div class="seva-hero-search-wrap">
                  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" class="seva-search-icon" aria-hidden="true">
                    <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
                  </svg>
                  <input
                    type="search"
                    name="q"
                    id="hero-seva-search"
                    class="seva-hero-search-input"
                    placeholder="Search PAN, GST, Gumasta, FSSAI, Drug Licence, Print..."
                    aria-label="Search all {total_services_count} services"
                    role="combobox"
                    aria-autocomplete="list"
                    aria-controls="hero-search-results"
                    aria-expanded="false"
                  />
                  <button type="button" id="hero-search-clear" class="seva-search-clear" aria-label="Clear hero search" hidden>&times;</button>
                  <div id="hero-search-results" class="seva-hero-results" role="listbox" aria-label="Matching services preview" hidden></div>
                </div>
                <p class="seva-hero-search-hint">Type a keyword for instant service matches, or press Enter to view all in the directory.</p>

                <!-- Quick Service Pills (Instant Jump) -->
                <div class="seva-quick-pills-wrap" aria-label="Popular search shortcuts">
                  <span class="seva-pills-title">Popular:</span>
                  <button type="button" class="seva-quick-pill" data-query="PAN">New PAN</button>
                  <button type="button" class="seva-quick-pill" data-query="Udyam">Udyam MSME</button>
                  <button type="button" class="seva-quick-pill" data-query="Gumasta">Gumasta / Shop Act</button>
                  <button type="button" class="seva-quick-pill" data-query="GST">GST</button>
                  <button type="button" class="seva-quick-pill" data-query="FSSAI">FSSAI</button>
                  <button type="button" class="seva-quick-pill" data-query="Drug">FDA Drug Licence</button>
                  <button type="button" class="seva-quick-pill" data-query="Print">PVC / Print</button>
                </div>

                <div class="seva-hero-finder-actions">
                  <a class="button button--primary seva-btn-saffron" href="/digital-seva-kendra-services">
                    <span>Explore All {total_services_count} Services</span>
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                  </a>
                  <a
                    class="button seva-btn-wa-hero"
                    href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra%2C%20I%20would%20like%20to%20send%20my%20documents%20on%20WhatsApp%20for%20filing%20and%20collect%20finished%20prints%20at%20Neelkanth%20Stationery."
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    {WA_SVG}
                    <span>Start on WhatsApp, Pick Up at Counter</span>
                  </a>
                  <a class="button button--ghost seva-btn-outline-light" href="/digital-seva-kendra-contact#request-track">
                    <span>Enquire / Status</span>
                  </a>
                </div>
              </form>
            </div>

            <div class="seva-hero-right">
              <!-- Services at a Glance (9 Categories inside Hero fold) -->
              <div class="seva-glance-wrap" aria-labelledby="glance-title">
                <div class="seva-glance-header">
                  <h2 id="glance-title">Services at a Glance</h2>
                  <a href="/digital-seva-kendra-services">View All {total_services_count} &rarr;</a>
                </div>
                <div class="seva-glance-grid">
                  {''.join(glance_cards_html)}
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- White Horizontal Stats & Portal Assistance Strip (Directly Below Hero Fold) -->
      <section class="seva-white-metrics-band" aria-label="Centre highlights and supported portals">
        <div class="seva-container">
          <div class="seva-trust-grid">
            <div class="seva-trust-card">
              <span class="seva-trust-num" data-stat-target="{total_services_count}" data-stat-suffix="+">{total_services_count}+</span>
              <span class="seva-trust-lbl">Services in Directory</span>
            </div>
            <div class="seva-trust-card">
              <span class="seva-trust-num" data-stat-target="100" data-stat-suffix="%">100%</span>
              <span class="seva-trust-lbl">Transparent Assistance Fees</span>
            </div>
            <div class="seva-trust-card">
              <span class="seva-trust-num">Same Day</span>
              <span class="seva-trust-lbl">Walk-in &amp; WhatsApp Desk</span>
            </div>
            <div class="seva-trust-card">
              <span class="seva-trust-num">Bhayander (E)</span>
              <span class="seva-trust-lbl">Navghar Rd, Chandan Park</span>
            </div>
          </div>

          <div class="seva-compliance-strip" aria-label="Supported documentation and portal workflows">
            <span class="seva-compliance-label">Portal Assistance:</span>
            <div class="seva-compliance-items">
              <span>PAN &amp; Passport</span>
              <span>Shop Act (Gumasta)</span>
              <span>Udyam MSME</span>
              <span>GST Compliance</span>
              <span>FSSAI FoSCoS</span>
              <span>Maharashtra FDA</span>
              <span>MahaRERA</span>
              <span>FYJC &amp; Student Forms</span>
              <span>PVC &amp; Xerox</span>
            </div>
          </div>
        </div>
      </section>

      <!-- Transparency & Regulatory Disclaimer Card -->
      <!-- SECTION:disclaimer -->
      <section class="seva-disclaimer-section" aria-label="Transparent pricing principles">
        <div class="seva-disclaimer-card">
          <div class="seva-disclaimer-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
              <path d="M12 8v4M12 16h.01"/>
            </svg>
          </div>
          <div class="seva-disclaimer-body">
            <h3>Our Transparency Promise: Clean Fees &amp; Responsible Representation</h3>
            <div class="seva-disclaimer-summary-grid">
              <div class="seva-disclaimer-summary-item">
                <strong>1. Assistance Fees Only</strong>
                <span>Govt / statutory fees extra at actuals with official receipts.</span>
              </div>
              <div class="seva-disclaimer-summary-item">
                <strong>2. Regulated Filings</strong>
                <span>Documentation &amp; portal assistance; final approval by authority.</span>
              </div>
              <div class="seva-disclaimer-summary-item">
                <strong>3. Free Portals (e.g. Udyam)</strong>
                <span>Fee is strictly for guided data check &amp; portal submission.</span>
              </div>
            </div>
            <details class="seva-disclaimer-more">
              <summary>Read full fee &amp; regulatory terms</summary>
              <div class="seva-disclaimer-full">
                <p>
                  <strong>1. Service / Assistance Charges Only:</strong> The charges shown on this page represent our professional digital assistance, documentation check, formatting, and portal submission. Government fees, statutory fees, taxes, stamp duty, notary charges, and material charges are extra at actuals unless explicitly included in the selected service. Our desk will confirm the total before proceeding.
                </p>
                <p>
                  <strong>2. Regulated Services Disclaimer:</strong> Regulated registrations (Drug Licences, FSSAI, MahaRERA, Passports) are documentation assistance services. Final approvals remain subject to department inspection, eligibility, and statutory verification.
                </p>
                <p>
                  <strong>3. Free Portals:</strong> Portals such as Udyam MSME offer free government registration on official sites. Sarathi charges strictly for digital guidance, data validation, and portal submission.
                </p>
              </div>
            </details>
          </div>
        </div>
      </section>

      <!-- Quick Print & PVC Card Fast-Track Strip + 4 Physical Print & Office Add-Ons -->
      <!-- SECTION:print_strip -->
      <section id="quick-print-strip" class="seva-print-strip-wrap" aria-labelledby="print-strip-title">
        <div class="seva-container">
          <div class="seva-print-strip">
            <div class="seva-print-strip-main">
              <div class="seva-print-strip-copy">
                <span class="tag-core">One-Stop Print &amp; Documentation Counter</span>
                <h2 id="print-strip-title">Fast Print, Xerox, Lamination, Stamps &amp; PVC Desk</h2>
                <p>Built right inside <strong>Neelkanth Stationery</strong>: send PDFs or photos on WhatsApp for B&amp;W A4 print (₹3), Colour A4 (₹10), Photocopy (₹2), high-DPI scanning, lamination, PVC cards, or rubber stamps—and pick everything up at Shop No. 14.</p>
              </div>
              <div class="seva-print-strip-visual">
                <img
                  src="assets/digital-seva/fast-print-xerox-pvc.svg"
                  alt="Illustrative high-speed printer, lamination scan badge, and PVC smart card output"
                  width="420"
                  height="260"
                  loading="lazy"
                />
              </div>
            </div>
            <div class="seva-print-strip-actions" role="group" aria-label="Quick print and PVC actions">
              <button type="button" class="button button--outline seva-btn-details seva-print-chip" data-service-id="134">B&amp;W A4 Print (₹3)</button>
              <button type="button" class="button button--outline seva-btn-details seva-print-chip" data-service-id="135">Colour Print (₹10)</button>
              <button type="button" class="button button--outline seva-btn-details seva-print-chip" data-service-id="136">Photocopy (₹2)</button>
              <button type="button" class="button button--outline seva-btn-details seva-print-chip" data-service-id="139">Scan &amp; Email / WA</button>
              <button type="button" class="button button--outline seva-btn-details seva-print-chip" data-service-id="140">A4 / A3 Lamination</button>
              <button type="button" class="button button--outline seva-btn-details seva-print-chip" data-service-id="142">Passport Photos (8 Copies)</button>
              <button type="button" class="button button--outline seva-btn-details seva-print-chip" data-service-id="7">PVC Card Print</button>
              <a
                class="button button--primary seva-print-wa"
                href="https://wa.me/919372148452?text=Hello%20Sarathi%20Print%20%26%20PVC%20Desk%2C%20I%20would%20like%20to%20send%20files%20on%20WhatsApp%20and%20pick%20up%20prints%20%2F%20stamps%20%2F%20PVC%20cards%20at%20Neelkanth%20Stationery."
                target="_blank"
                rel="noopener noreferrer"
              >
                {WA_SVG}
                <span>Send Files on WhatsApp</span>
              </a>
            </div>
          </div>

          <!-- 4th Service Pillar: Physical Print & Office Add-Ons -->
          <div class="seva-physical-pillars" aria-label="Physical print and stationery add-ons">
            <article class="seva-pillar-addon-card">
              <span class="seva-addon-kicker">Pillar 1 • Print Counter</span>
              <h3>Document Printing &amp; Xerox</h3>
              <p>High-speed B&amp;W and colour printing, bulk photocopying, and high-DPI document scanning formatted to exact government portal specs.</p>
            </article>
            <article class="seva-pillar-addon-card">
              <span class="seva-addon-kicker">Pillar 2 • ID &amp; Finish</span>
              <h3>PVC Cards &amp; Lamination</h3>
              <p>Instant thermal lamination for official certificates and durable wallet-sized PVC card printing for PAN, Aadhaar, and Udyam IDs.</p>
            </article>
            <article class="seva-pillar-addon-card">
              <span class="seva-addon-kicker">Pillar 3 • New Business</span>
              <h3>Business Launch Essentials</h3>
              <p>Same-day rubber stamps (self-inking and polymer), visiting cards, bill books, and letterheads—ideal right after Gumasta or GST filing.</p>
            </article>
            <article class="seva-pillar-addon-card">
              <span class="seva-addon-kicker">Pillar 4 • Stationery Desk</span>
              <h3>Binding &amp; Office Supplies</h3>
              <p>Spiral binding for project reports or legal deeds, plus display files, folders, and everyday office stationery stocked on-site.</p>
            </article>
          </div>
        </div>
      </section>

      <!-- Popular / Most Requested Services Section -->
      <!-- SECTION:popular -->
      <section id="popular" class="seva-section seva-section--popular" aria-labelledby="popular-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Frequently Requested in Bhayander</span>
            <h2 id="popular-title">Popular Citizen &amp; Business Services</h2>
            <p>Clear upfront rates, document requirements, and express turnaround for our most requested daily services.</p>
          </div>

          <div class="seva-popular-grid">
            {''.join(popular_cards_html)}
          </div>

          <div class="seva-popular-more">
            <p>Looking for a specific licence, registration, or print service?</p>
            <a class="button button--outline" href="/digital-seva-kendra-services">
              <span>View All {total_services_count} Services in Master Directory &rarr;</span>
            </a>
          </div>
        </div>
      </section>

      <!-- Startup & Business Bundles -->
      <!-- SECTION:packages -->
      <section id="packages" class="seva-section" aria-labelledby="packages-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">All-in-One Bundles</span>
            <h2 id="packages-title">Startup &amp; Business Packages</h2>
            <p>Complete documentation, branding, and registration packages tailored for new ventures in Mira-Bhayandar.</p>
          </div>

          <div class="seva-pkg-filters" role="group" aria-label="Filter startup packages">
            <button type="button" class="seva-pkg-filter active" data-pkg-filter="all" aria-pressed="true">All Bundles ({len(seva_packages)})</button>
            <button type="button" class="seva-pkg-filter" data-pkg-filter="business" aria-pressed="false">Business &amp; Branding</button>
            <button type="button" class="seva-pkg-filter" data-pkg-filter="food-pharma" aria-pressed="false">Food &amp; Pharmacy</button>
            <button type="button" class="seva-pkg-filter" data-pkg-filter="property-trade" aria-pressed="false">Property, E-com &amp; Trade</button>
            <button type="button" class="seva-pkg-filter" data-pkg-filter="career" aria-pressed="false">Student &amp; Career</button>
          </div>

          <div class="seva-packages-grid">
            {''.join(package_cards_html)}
          </div>
        </div>
      </section>

      <!-- Interactive Master Service Directory -->
      <!-- SECTION:services -->
      <section id="services" class="seva-section seva-section--services" aria-labelledby="services-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Master Directory</span>
            <h2 id="services-title">Browse {total_services_count} Services with Transparent Rates</h2>
            <p>Filter by vertical, search by keyword, view required document checklists, and enquire directly.</p>
          </div>

          <!-- Sticky Search & Filter Controls -->
          <div class="seva-filter-controls" id="directory-controls">
            <!-- Search Input -->
            <div class="seva-search-wrap">
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" class="seva-search-icon" aria-hidden="true">
                <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
              </svg>
              <input
                type="search"
                id="seva-search"
                class="seva-search-input"
                placeholder="Search by service name, documents, or fee (e.g. PAN, GST, FSSAI, Drug Licence, Udyam, Resume, Xerox)..."
                aria-label="Search directory"
              />
              <button type="button" id="seva-search-clear" class="seva-search-clear" aria-label="Clear search" hidden>&times;</button>
            </div>

            <!-- Category Filter Tabs -->
            <div class="seva-tabs-wrapper" role="group" aria-label="Service categories">
              <button type="button" class="seva-tab active" data-filter="all" aria-pressed="true">
                <span>All Services ({total_services_count})</span>
              </button>
              <button type="button" class="seva-tab" data-filter="citizen" aria-pressed="false">{CATEGORY_ICONS["citizen"]}<span>Citizen &amp; Govt</span></button>
              <button type="button" class="seva-tab" data-filter="business" aria-pressed="false">{CATEGORY_ICONS["business"]}<span>Business &amp; GST</span></button>
              <button type="button" class="seva-tab" data-filter="pharmacy" aria-pressed="false">{CATEGORY_ICONS["pharmacy"]}<span>Pharmacy &amp; FDA</span></button>
              <button type="button" class="seva-tab" data-filter="food" aria-pressed="false">{CATEGORY_ICONS["food"]}<span>Food &amp; FSSAI</span></button>
              <button type="button" class="seva-tab" data-filter="property" aria-pressed="false">{CATEGORY_ICONS["property"]}<span>Property &amp; MahaRERA</span></button>
              <button type="button" class="seva-tab" data-filter="ecommerce" aria-pressed="false">{CATEGORY_ICONS["ecommerce"]}<span>E-commerce</span></button>
              <button type="button" class="seva-tab" data-filter="student" aria-pressed="false">{CATEGORY_ICONS["student"]}<span>Student &amp; Career</span></button>
              <button type="button" class="seva-tab" data-filter="design" aria-pressed="false">{CATEGORY_ICONS["design"]}<span>Design &amp; Growth</span></button>
              <button type="button" class="seva-tab" data-filter="printing" aria-pressed="false">{CATEGORY_ICONS["printing"]}<span>Printing &amp; Xerox</span></button>
            </div>

            <!-- Secondary Toolbar: Quick Filters & Sorting -->
            <div class="seva-filter-secondary">
              <div class="seva-quick-chips" aria-label="Quick filters">
                <button type="button" class="seva-chip active" aria-pressed="true" data-chip="all">All</button>
                <button type="button" class="seva-chip" aria-pressed="false" data-chip="printing">Printing &amp; Photo</button>
                <button type="button" class="seva-chip" aria-pressed="false" data-chip="business">🏢 Business Licences</button>
                <button type="button" class="seva-chip" aria-pressed="false" data-chip="under300">🏷️ Under ₹300</button>
              </div>

              <div class="seva-sort-wrap">
                <label for="seva-sort" class="seva-sort-label">Sort:</label>
                <select id="seva-sort" class="seva-sort-select" aria-label="Sort services">
                  <option value="default">Recommended</option>
                  <option value="price-asc">Fee: Low to High</option>
                  <option value="price-desc">Fee: High to Low</option>
                  <option value="name-asc">Name: A to Z</option>
                </select>
              </div>
            </div>

            <div class="seva-filter-status" id="filter-status" aria-live="polite">
              Showing <strong id="filter-visible-count">16</strong> of <span id="filter-total-count">{total_services_count}</span> services
            </div>
          </div>

          <!-- Cross-Sell Bundle Callout for Business & Compliance Visitors -->
          <div class="seva-crosssell-banner" role="note" aria-label="New Business Starter Add-On">
            <div>
              <strong>Applying for Gumasta / GST / Udyam?</strong>
              <span>Ask at the Neelkanth Stationery counter for a <em>New Business Starter Pack</em> (Self-Inking Rubber Stamp + Laminated Certificate + Document Folder).</span>
            </div>
            <a class="button button--outline" href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra,%20I%20am%20applying%20for%20Gumasta/GST%20and%20want%20to%20know%20about%20the%20New%20Business%20Starter%20Pack%20at%20Neelkanth%20Stationery." target="_blank" rel="noopener noreferrer">Ask About Starter Pack &rarr;</a>
          </div>

          <!-- Services Grid -->
          <div class="seva-services-grid" id="services-grid">
            {''.join(service_cards_html)}
          </div>

          <!-- Progressive Disclosure / Pagination Controls -->
          <div class="seva-pagination-wrap" id="seva-pagination">
            <div class="seva-progress-indicator">
              <span id="pagination-status-text">Showing 16 of {total_services_count} services</span>
              <div class="seva-progress-bar"><div class="seva-progress-fill" id="pagination-progress-fill"></div></div>
            </div>
            <div class="seva-pagination-actions">
              <button type="button" id="load-more-btn" class="button button--primary seva-load-more">
                <span>Load More Services (+16)</span>
              </button>
              <button type="button" id="show-all-btn" class="button button--ghost seva-show-all">
                <span>Show All ({total_services_count})</span>
              </button>
            </div>
          </div>

          <div id="no-services-found" class="seva-no-results" hidden>
            <p>No services matched your search query. Try another keyword or message our desk directly on WhatsApp.</p>
            <a class="button button--primary" href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra,%20I%20cannot%20find%20the%20service%20I%20need.%20Can%20you%20help?" target="_blank" rel="noopener noreferrer">Ask on WhatsApp</a>
          </div>
        </div>
      </section>

      <!-- Online Service Request Flow & Status Tracker -->
      <!-- SECTION:request_track -->
      <section id="request-track" class="seva-section seva-section--request" aria-labelledby="request-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Digital Desk</span>
            <h2 id="request-title">Request Assistance &amp; Ask for an Update</h2>
            <p>Prepare an enquiry to send on WhatsApp, or ask our desk about an existing application. Your request is confirmed only when our team replies.</p>
          </div>

          <div class="seva-request-panel-wrap">
            <!-- Mode Switcher Tabs -->
            <div class="seva-tab-nav" role="tablist" aria-label="Request or track">
              <button type="button" class="seva-subtab active" id="tab-btn-request" role="tab" aria-selected="true" aria-controls="panel-request">
                📝 Request Assistance
              </button>
              <button type="button" class="seva-subtab" id="tab-btn-track" role="tab" aria-selected="false" tabindex="-1" aria-controls="panel-track">
                🔍 Ask About Application Status
              </button>
            </div>

            <!-- Panel 1: Online Request Form -->
            <div class="seva-subpanel active" id="panel-request" role="tabpanel" aria-labelledby="tab-btn-request">
              <div class="seva-form-box">
                <form id="seva-request-form" class="seva-form" novalidate>
                  <p id="request-error" class="seva-form-error" role="alert" hidden></p>
                  <div class="seva-form-grid">
                    <div class="form-group full-width">
                      <label for="request-service-select">Select Service Needed <span class="req">*</span></label>
                      <select id="request-service-select" class="form-input" aria-describedby="request-error" required>
                        <option value="">-- Choose from {total_services_count} services --</option>
                        {''.join(service_select_options_html)}
                      </select>
                    </div>

                    <div class="form-group">
                      <label for="request-name">Your Full Name <span class="req">*</span></label>
                      <input type="text" id="request-name" class="form-input" maxlength="100" aria-describedby="request-error" placeholder="e.g. Ramesh Patel" required autocomplete="name" />
                    </div>

                    <div class="form-group">
                      <label for="request-phone">WhatsApp Mobile Number <span class="req">*</span></label>
                      <input type="tel" id="request-phone" class="form-input" inputmode="tel" maxlength="20" aria-describedby="request-error" placeholder="10-digit mobile or +91 followed by 10 digits" required autocomplete="tel" />
                    </div>

                    <fieldset class="form-group full-width seva-fieldset">
                      <legend class="form-label">Preferred Mode of Assistance <span class="req">*</span></legend>
                      <div class="seva-radio-group">
                        <label class="seva-radio-label">
                          <input type="radio" name="service-mode" value="walk-in" checked />
                          <span>🏢 Walk-in at Navghar Road Centre (Chandan Park, Bhayander East)</span>
                        </label>
                        <label class="seva-radio-label">
                          <input type="radio" name="service-mode" value="online-wa" />
                          <span>📱 Digital Online Filing via WhatsApp</span>
                        </label>
                      </div>
                    </fieldset>

                    <div class="form-group full-width">
                      <label for="request-notes">Notes or Documents Status (Optional)</label>
                      <input type="text" id="request-notes" class="form-input" maxlength="1000" aria-describedby="request-error" placeholder="e.g. I have Aadhaar and PAN card ready; need guidance on electricity bill" />
                    </div>
                  </div>

                  <div class="seva-form-actions">
                    <button type="submit" class="button button--primary seva-submit-btn" disabled>
                      <span>Prepare WhatsApp Enquiry</span>
                      <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                    </button>
                    <p class="seva-form-note">Nothing is sent until you press Send in WhatsApp. Please do not include passwords, OTPs, or identity document numbers in this form.</p>
                  </div>
                </form>

                <noscript><p>To request assistance, <a href="https://wa.me/918369704457" target="_blank" rel="noopener noreferrer">contact us on WhatsApp</a> or call <a href="tel:+918369704457">+91 83697 04457</a>.</p></noscript>
                <!-- Prepared WhatsApp handoff; no server registration -->
                <div id="request-confirmation" class="seva-confirmation-card" tabindex="-1" hidden>
                  <div class="seva-confirm-header">
                    <div class="seva-confirm-icon" aria-hidden="true">✓</div>
                    <div>
                      <h3>Your WhatsApp Enquiry Is Ready</h3>
                      <p class="seva-confirm-sub">Open WhatsApp and press Send. This is not a booking confirmation; our team will reply with availability, charges, and next steps.</p>
                    </div>
                  </div>
                  <div class="seva-confirm-body">
                    <ul class="seva-confirm-details">
                      <li><strong>Service:</strong> <span id="confirm-service-name">-</span></li>
                      <li><strong>Customer:</strong> <span id="confirm-customer-name">-</span></li>
                      <li><strong>Mode:</strong> <span id="confirm-service-mode">-</span></li>
                      <li><strong>Assistance fee:</strong> <span id="confirm-service-price">-</span></li>
                    </ul>
                  </div>
                  <div class="seva-confirm-actions">
                    <a id="confirm-wa-btn" class="button button--primary" href="#" target="_blank" rel="noopener noreferrer">
                      {WA_SVG}
                      <span>Open WhatsApp to Send</span>
                    </a>
                    <button type="button" id="edit-enquiry-btn" class="button button--outline">
                      <span>Edit Enquiry</span>
                    </button>
                    <button type="button" id="new-enquiry-btn" class="button button--ghost">Start New Enquiry</button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Panel 2: Status enquiry via staff -->
            <div class="seva-subpanel" id="panel-track" role="tabpanel" aria-labelledby="tab-btn-track" hidden>
              <div class="seva-tracker-box">
                <p>For the latest status, send the reference from your receipt or earlier conversation to our desk. This website does not look up applications or verify their progress.</p>
                <form id="seva-status-form" novalidate>
                  <label for="track-id-input">Application / enquiry reference</label>
                  <p id="track-error" class="seva-form-error" role="alert" hidden></p>
                  <div class="seva-tracker-search-row">
                    <input type="text" id="track-id-input" class="form-input seva-track-input" placeholder="Enter the reference shared with you" maxlength="80" required aria-describedby="track-error" />
                    <button type="submit" id="track-submit-btn" class="button button--primary" disabled>Prepare Status Enquiry</button>
                  </div>
                </form>
                <noscript><p>To ask about an existing application, <a href="https://wa.me/918369704457" target="_blank" rel="noopener noreferrer">message our desk on WhatsApp</a> or call <a href="tel:+918369704457">+91 83697 04457</a>.</p></noscript>
                <p id="tracker-display" class="seva-tracker-note-box" tabindex="-1" hidden>
                  Your status enquiry is ready. Open WhatsApp and press Send; our team will check the reference and reply.
                  <a id="tracker-wa-help" class="button button--primary" href="https://wa.me/918369704457" target="_blank" rel="noopener noreferrer">Ask Staff on WhatsApp</a>
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Customer Reviews & Local Trust Signals -->
      <!-- SECTION:reviews -->
      <section id="reviews" class="seva-section seva-section--reviews" aria-labelledby="reviews-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Customer Feedback</span>
            <h2 id="reviews-title">Share Your Experience</h2>
            <p>Visited our centre or used our assistance? Tell us what went well and what we can improve.</p>
            <a class="button button--outline" href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra%2C%20I%20would%20like%20to%20share%20feedback%20about%20my%20experience." target="_blank" rel="noopener noreferrer">Share Feedback on WhatsApp</a>
          </div>

          <!-- Local Workflow Highlights -->
          <div class="seva-reviews-grid" aria-label="Local customer documentation workflows">
            <article class="seva-review-card">
              <div class="seva-review-top">
                <span class="seva-review-service">Shop Act &amp; Udyam</span>
              </div>
              <p class="seva-review-text">
                “Brought my shop rent agreement and Aadhaar to the Navghar Road counter. They checked every field first, resized the documents, and handed over the portal acknowledgment receipt the same afternoon.”
              </p>
              <div class="seva-reviewer-footer">
                <span class="seva-reviewer-avatar" aria-hidden="true">RS</span>
                <div class="seva-reviewer-info">
                  <strong>Retail Shop Owner</strong>
                  <span>Navghar Road, Bhayander East</span>
                </div>
              </div>
            </article>

            <article class="seva-review-card">
              <div class="seva-review-top">
                <span class="seva-review-service">FSSAI Registration Prep</span>
              </div>
              <p class="seva-review-text">
                “Clear breakdown of assistance charges versus the official government fee before filing. Saved me multiple trips by spotting a mismatch in my address proof prior to FoSCoS submission.”
              </p>
              <div class="seva-reviewer-footer">
                <span class="seva-reviewer-avatar" aria-hidden="true">HF</span>
                <div class="seva-reviewer-info">
                  <strong>Home Food Entrepreneur</strong>
                  <span>Chandan Park, Bhayander East</span>
                </div>
              </div>
            </article>

            <article class="seva-review-card">
              <div class="seva-review-top">
                <span class="seva-review-service">Student Form &amp; PDF Prep</span>
              </div>
              <p class="seva-review-text">
                “Needed marksheets merged below the portal KB limit and passport photos cropped to exact dimensions. Everything was formatted neatly and uploaded while I reviewed the preview.”
              </p>
              <div class="seva-reviewer-footer">
                <span class="seva-reviewer-avatar" aria-hidden="true">CA</span>
                <div class="seva-reviewer-info">
                  <strong>College Applicant</strong>
                  <span>Indralok, Bhayander East</span>
                </div>
              </div>
            </article>

            <article class="seva-review-card">
              <div class="seva-review-top">
                <span class="seva-review-service">PVC Print &amp; Lamination</span>
              </div>
              <p class="seva-review-text">
                “Sent my PDF over WhatsApp before stepping out from Mira Road and picked up crisp laminated copies and a PVC-style card printout within minutes at the counter.”
              </p>
              <div class="seva-reviewer-footer">
                <span class="seva-reviewer-avatar" aria-hidden="true">WC</span>
                <div class="seva-reviewer-info">
                  <strong>Walk-In &amp; WhatsApp Customer</strong>
                  <span>Mira Road East</span>
                </div>
              </div>
            </article>
          </div>
          <p class="seva-reviews-note">
            Note: The examples above illustrate typical local documentation journeys at our Bhayander East centre. All portal filings are assistance-based; statutory approvals remain subject to official department verification.
          </p>
        </div>
      </section>

      <!-- From Our Local Guides & Areas We Serve -->
      <!-- SECTION:local_guides -->
      <section id="local-guides" class="seva-section seva-section--guides" aria-labelledby="guides-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">From Our Local Guides</span>
            <h2 id="guides-title">Mira-Bhayandar Checklists &amp; Areas We Serve</h2>
            <p>Practical document checklists before you visit our Chandan Park, Navghar Road desk—strictly for documentation preparation and portal submission assistance.</p>
          </div>

          <div class="seva-guides-grid">
            <article class="seva-guide-card">
              <span class="seva-guide-kicker">MBMC &amp; Local Business</span>
              <h3>Gumasta (Shop Act) &amp; Local Certificate Prep</h3>
              <ul>
                <li>Aadhaar &amp; PAN card of proprietor / partners</li>
                <li>Shop electricity bill + rent agreement / ownership proof</li>
                <li>Passport photo &amp; signed self-declaration (if applicable)</li>
              </ul>
              <div class="seva-guide-actions">
                <button type="button" class="button button--outline seva-btn-details" data-service-id="33">Check Shop Act Checklist</button>
              </div>
            </article>

            <article class="seva-guide-card">
              <span class="seva-guide-kicker">Food &amp; Compliance</span>
              <h3>FSSAI &amp; Udyam Documentation Prep</h3>
              <ul>
                <li>Identity &amp; address proof matching business premises</li>
                <li>Clear food category / NIC activity details</li>
                <li>Digital photo &amp; signature formatted to portal size</li>
              </ul>
              <div class="seva-guide-actions">
                <button type="button" class="button button--outline seva-btn-details" data-service-id="68">Check FSSAI Checklist</button>
              </div>
            </article>

            <article class="seva-guide-card">
              <span class="seva-guide-kicker">Students &amp; Walk-In</span>
              <h3>Admission Forms, PDF &amp; PVC Print Prep</h3>
              <ul>
                <li>Original marksheets, LC, and category/domicile proofs</li>
                <li>PDF merge, split &amp; compression under portal KB limits</li>
                <li>Instant passport photos, A4 lamination &amp; PVC-style prints</li>
              </ul>
              <div class="seva-guide-actions">
                <button type="button" class="button button--outline seva-btn-details" data-service-id="153">Check PDF / Print Checklist</button>
              </div>
            </article>
          </div>

          <div class="seva-locality-box">
            <div class="seva-locality-header">
              <h3>Areas We Serve Across Mira-Bhayandar</h3>
              <p>Select your locality to pre-fill your area in the WhatsApp enquiry form below, or walk in 5–7 minutes from Bhayander East station.</p>
            </div>
            <div class="seva-locality-pills" role="group" aria-label="Select your service locality">
              <button type="button" class="seva-locality-pill" data-locality="Bhayander East">Bhayander East</button>
              <button type="button" class="seva-locality-pill" data-locality="Bhayandar West">Bhayandar West</button>
              <button type="button" class="seva-locality-pill" data-locality="Mira Road">Mira Road</button>
              <button type="button" class="seva-locality-pill" data-locality="Chandan Park, Bhayander East">Chandan Park</button>
              <button type="button" class="seva-locality-pill" data-locality="Navghar Road, Bhayander East">Navghar Road</button>
              <button type="button" class="seva-locality-pill" data-locality="Indralok (Phases 1–6), Bhayander East">Indralok (Phases 1–6)</button>
              <button type="button" class="seva-locality-pill" data-locality="Jesal Park, Bhayander East">Jesal Park</button>
              <button type="button" class="seva-locality-pill" data-locality="Navghar Village, Bhayander East">Navghar Village</button>
              <button type="button" class="seva-locality-pill" data-locality="Goddev, Bhayander East">Goddev</button>
              <button type="button" class="seva-locality-pill" data-locality="Cabin Road, Bhayander East">Cabin Road</button>
              <button type="button" class="seva-locality-pill" data-locality="Station Road, Bhayander East">Station Road</button>
            </div>
          </div>
        </div>
      </section>

      <!-- How It Works Section -->
      <!-- SECTION:how_it_works -->
      <section id="how-it-works" class="seva-section" aria-labelledby="how-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Simple Workflow</span>
            <h2 id="how-title">How Digital Assistance Works at Sarathi</h2>
            <p>Getting your documents and licences in order is fast and hassle-free.</p>
          </div>

          <div class="seva-steps-grid">
            <div class="seva-step-card">
              <span class="seva-step-number">01</span>
              <h3>Enquire &amp; Document Review</h3>
              <p>Send your document photos or PDFs on WhatsApp, or visit our centre at Navghar Road (Chandan Park), Bhayander East. We inspect your papers for eligibility, missing details, and exact statutory fees.</p>
            </div>
            <div class="seva-step-card">
              <span class="seva-step-number">02</span>
              <h3>Digital Processing &amp; Filing</h3>
              <p>We perform accurate data entry, image formatting, document resizing, and submission on authorized government or compliance portals after checking the details with you.</p>
            </div>
            <div class="seva-step-card">
              <span class="seva-step-number">03</span>
              <h3>Receipt &amp; Tracking Handover</h3>
              <p>You receive instant government acknowledgment slips, application reference numbers, tracking links, and physical printed certificates or cards upon delivery.</p>
            </div>
          </div>
        </div>
      </section>

      <!-- Location, Hours & Direct Contact -->
      <!-- SECTION:contact -->
      <section id="contact" class="seva-section" aria-labelledby="contact-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Visit Us in Bhayander East</span>
            <h2 id="contact-title">Timings, Location &amp; Contact Details</h2>
            <p>Conveniently located at Chandan Park, Navghar Road with fast walk-in support and dedicated WhatsApp assistance.</p>
          </div>

          <div class="seva-contact-grid">
            <!-- Details Card -->
            <div class="seva-contact-info-card">
              <h3>Sarathi Digital Seva Kendra</h3>
              <p class="seva-contact-sub">Co-located inside <strong>Neelkanth Stationery</strong> • Sister division of Sarathi Smart Solutions</p>

              <div class="seva-contact-item">
                <div class="seva-contact-item-icon" aria-hidden="true">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2a8 8 0 0 0-8 8c0 5.25 8 12 8 12s8-6.75 8-12a8 8 0 0 0-8-8zm0 11a3 3 0 1 1 0-6 3 3 0 0 1 0 6z"/></svg>
                </div>
                <div>
                  <strong>Address &amp; Landmark</strong>
                  <address>Shop No. 14, Rashmi Laxmi, Subbalaxmi Sadan, Navghar Road, Chandan Park, Bhayander East, Mira-Bhayandar, Maharashtra 401105</address>
                  <p class="seva-landmark-note">📍 Walking distance from Bhayander East Railway Station — located inside <strong>Neelkanth Stationery</strong> on Navghar Road.</p>
                </div>
              </div>

              <div class="seva-contact-item">
                <div class="seva-contact-item-icon" aria-hidden="true">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>
                </div>
                <div>
                  <strong>Operating Hours</strong>
                  <p>
                    <strong>Digital Seva Desk:</strong> Mon–Sat, 9:30 AM – 8:30 PM <small class="text-muted">(Sunday: Prior appointment)</small><br />
                    <strong>Neelkanth Stationery &amp; Print Counter:</strong> Mon–Sat, 9:00 AM – 10:00 PM
                  </p>
                  <p class="seva-contact-status-wrap">
                    <span class="seva-badge seva-badge--status seva-contact-live-status" id="live-centre-status" aria-live="polite">
                      <span class="status-dot"></span> Mon–Sat 9:30 AM – 8:30 PM; Sunday by prior appointment
                    </span>
                  </p>
                </div>
              </div>

              <div class="seva-contact-item">
                <div class="seva-contact-item-icon" aria-hidden="true">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
                </div>
                <div>
                  <strong>Direct Inquiry (Call / WhatsApp)</strong>
                  <p>
                    <a href="tel:+918369704457">+91 83697 04457</a> <small class="text-muted">(Digital Seva Desk)</small><br />
                    <a href="tel:+919372148452">+91 93721 48452</a> <small class="text-muted">(Stationery &amp; Print Counter)</small>
                  </p>
                </div>
              </div>

              <!-- Side-by-Side Storefront Signage Guide -->
              <div class="seva-storefront-locator">
                <div class="seva-storefront-badge-pair" aria-hidden="true">
                  <span class="seva-sign-sarathi">Sarathi Digital Seva Kendra</span>
                  <span class="seva-sign-plus">×</span>
                  <span class="seva-sign-neelkanth">Neelkanth Stationery</span>
                </div>
                <p>Look for the combined <strong>Neelkanth Stationery &amp; Sarathi Digital Seva Kendra</strong> signage at Shop No. 14, Rashmi Laxmi, Subbalaxmi Sadan (Navghar Road).</p>
              </div>

              <div class="seva-contact-item">
                <div class="seva-contact-item-icon" aria-hidden="true">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
                </div>
                <div>
                  <strong>Official Email</strong>
                  <p><a href="mailto:sarathidigitalsevakendra@gmail.com">sarathidigitalsevakendra@gmail.com</a></p>
                </div>
              </div>

              <div class="seva-contact-actions">
                <a class="button button--primary" href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra,%20I%20would%20like%20to%20visit%20or%20enquire" target="_blank" rel="noopener noreferrer">
                  {WA_SVG}
                  <span>Chat on WhatsApp</span>
                </a>
                <a class="button button--ghost" href="tel:+918369704457">
                  <span>Call 83697 04457</span>
                </a>
                <a class="button button--outline" href="https://share.google/iWIPNvJLy2FVB1wBf" target="_blank" rel="noopener noreferrer">
                  <span>Open in Google Maps &rarr;</span>
                </a>
                <a class="button button--ghost" href="sarathi-digital-seva.vcf" download="Sarathi-Digital-Seva-Kendra.vcf" title="Save Contact to Phone">
                  <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>
                  <span>Save Contact (vCard)</span>
                </a>
              </div>
            </div>

            <!-- Sister Division Spotlight Card -->
            <div class="seva-sister-division-card">
              <span class="seva-pkg-tag">Security &amp; Connectivity Division</span>
              <h3>Sarathi Smart Solutions</h3>
              <p>Planning CCTV security cameras, commercial Wi-Fi networking, biometric attendance, or smart automation for your shop, clinic, or home?</p>

              <ul class="seva-sister-features">
                <li>Turnkey HD &amp; IP CCTV camera setups with night vision</li>
                <li>Commercial Wi-Fi mesh routers &amp; structured LAN cabling</li>
                <li>Digital smart door locks &amp; video door phones</li>
                <li>Free site survey in Mira-Bhayandar with itemized quotations</li>
              </ul>

              <a class="button button--primary" href="/">Explore CCTV &amp; Security Division &rarr;</a>
            </div>
          </div>
        </div>
      </section>

      <!-- Frequently Asked Questions -->
      <!-- SECTION:faq -->
      <section id="faq" class="seva-section" aria-labelledby="faq-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Help &amp; Clarity</span>
            <h2 id="faq-title">Frequently Asked Questions</h2>
            <p>Everything you need to know about our services, pricing, and document workflows.</p>
          </div>

          <div class="seva-faq-accordion">
            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>What is Sarathi Digital Seva Kendra and what services do you provide?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>Sarathi Digital Seva Kendra is a digital facilitation centre based on Navghar Road (Chandan Park), Bhayander East. We assist citizens, students, and businesses with online government applications (PAN, Aadhaar appointment guidance, Voter ID), business compliance (Udyam MSME, Gumasta, GST, FSSAI), healthcare and property documentation (FDA drug licences, MahaRERA), resume drafting, online admissions, and high-quality printing, scanning, and lamination.</p>
              </div>
            </details>

            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>Are government or portal fees included in the prices shown?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>No. Our displayed rates are strictly for our professional digital assistance, verification, document formatting, and submission. Government statutory fees (such as PAN official fees, GST challans, FoSCoS portal fees, MahaRERA statutory fees, and stamp duties) are charged extra at exact actuals, with official receipts provided.</p>
              </div>
            </details>

            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>Can I submit documents via WhatsApp without visiting in person?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>Yes. For most services (PAN applications, GST amendments, Udyam registration, resume creation, print jobs, and online college forms), you can send clear photos or PDF documents directly to our verified WhatsApp number (+91 83697 04457). We process your application and send you the acknowledgement slip digitally.</p>
              </div>
            </details>

            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>Is government Udyam registration free? Why do you charge?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>Yes, the Ministry of MSME portal (udyamregistration.gov.in) provides free registration. We do not charge for the government certificate itself. Our fee of ₹450 is solely for guided digital assistance: validating business NIC codes, organizing Aadhaar/PAN details, formatting enterprise information, and checking details before portal submission.</p>
              </div>
            </details>

            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>Do you guarantee approval for FDA drug licences or FSSAI licences?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>No agency can legally guarantee approval. We provide comprehensive documentation preparation, checklist verification, and portal application assistance. The statutory authority (such as Maharashtra FDA or FoSCoS) conducts verification and inspection to determine eligibility and grant approval.</p>
              </div>
            </details>

            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>What is the turnaround time for PAN card applications?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>Timing depends on document readiness, portal availability, and processing by the issuing authority. Our desk will explain the expected steps after reviewing your documents. Please use the official acknowledgment to check progress after submission.</p>
              </div>
            </details>

            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>Do you serve nearby areas like Chandan Park, Indralok, and Jesal Park?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>Yes. Our physical centre is located at Shop No. 14, Subbalaxmi Sadan on Navghar Road in Chandan Park. We actively assist residents, students, and businesses from Chandan Park, Indralok (Phases 1 to 6), Jesal Park, Navghar Village, Goddev, Cabin Road, Station Road, and across Mira-Bhayandar through walk-ins or our dedicated WhatsApp desk.</p>
              </div>
            </details>

            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>How fast can I get a Shop Act (Gumasta) or FSSAI food license?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>Most basic registrations—such as Maharashtra Shop Act Intimation (Gumasta for under 10 employees) and Udyam MSME—are typically completed within 24 to 48 hours once all required documents (Aadhaar, PAN, electricity bill, rent agreement/ownership proof) are verified. FSSAI food safety registrations are submitted immediately upon verification, and we provide you with the application reference number and tracking slip on the same day.</p>
              </div>
            </details>

            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>What documents do I need for student admission forms (FYJC / Mumbai University)?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>You typically need your 10th/12th marksheet, School/College Leaving Certificate (LC), passport-size photo, signature scan, Aadhaar card, and caste/category certificate (if applicable). We also assist in generating your mandatory Academic Bank of Credits (ABC) ID.</p>
              </div>
            </details>

            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>Do you provide high-speed printing, xerox, and PVC card printing?</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>Yes. We offer crisp black &amp; white (₹3/page) and full-colour (₹10/page) laser printing, high-speed photocopying, document scanning, A4/A3 heat lamination, and PVC-style ID card printing with immediate same-day delivery.</p>
              </div>
            </details>
          </div>
        </div>
      </section>
<!-- SECTION:end_main -->
    </main>

    <!-- Interactive Service Detail & Document Requirements Modal -->
    <dialog id="seva-detail-modal" class="seva-modal" aria-labelledby="modal-service-title" aria-modal="true">
      <div class="seva-modal-content">
        <div class="seva-modal-header">
          <div class="seva-modal-badges">
            <span class="seva-category-pill" id="modal-category-pill">Category</span>
            <span class="seva-turnaround-badge" id="modal-turnaround-badge">Turnaround</span>
          </div>
          <button type="button" class="seva-modal-close" id="modal-close-btn" aria-label="Close dialog">&times;</button>
        </div>

        <h2 id="modal-service-title" class="seva-modal-title">Service Details</h2>

        <div class="seva-modal-pricing-box">
          <div class="seva-modal-price-col">
            <span class="seva-price-lbl" id="modal-price-label">Professional Assistance Fee</span>
            <strong class="seva-modal-price" id="modal-service-price">₹0</strong>
            <small class="seva-modal-pricetype" id="modal-service-pricetype">(Assistance Fee)</small>
          </div>
          <div class="seva-modal-fee-col">
            <span class="seva-price-lbl" id="modal-fee-label">Government / Statutory Fee</span>
            <strong class="seva-modal-officialfee" id="modal-official-fee">Extra at actual</strong>
            <small class="text-muted" id="modal-fee-note">Official receipts provided</small>
          </div>
        </div>

        <div class="seva-modal-section">
          <div class="seva-checklist-header">
            <h3 id="modal-checklist-title">Required Documents Checklist</h3>
            <span class="seva-checklist-counter" id="checklist-counter">0 of 0 ready</span>
          </div>
          <p class="seva-modal-tip">Check off the documents you have ready. We will include this status in your WhatsApp message!</p>
          <div class="seva-checklist-wrap" id="modal-checklist-wrap">
            <!-- Dynamically populated with interactive checkboxes -->
          </div>
        </div>

        <div class="seva-modal-section">
          <h3 id="modal-milestones-title">Standard Application Milestones</h3>
          <ol class="seva-milestones-list" id="modal-milestones-list">
            <li><strong>Initial Eligibility &amp; Review:</strong> Document check and requirement validation at our desk.</li>
            <li><strong>Digital Submission:</strong> Accurate entry and portal submission with instant acknowledgment slip.</li>
            <li><strong>Department Verification:</strong> Official authority review, biometric slot or inspection if applicable.</li>
            <li><strong>Handover:</strong> Digital certificate, e-card or physical post tracking handover.</li>
          </ol>
        </div>

        <div class="seva-modal-notes" id="modal-notes-box" hidden>
          <strong>Important Note:</strong>
          <p id="modal-notes-text"></p>
        </div>

        <div class="seva-modal-footer">
          <a id="modal-wa-btn" class="button button--primary seva-modal-wa" href="#" target="_blank" rel="noopener noreferrer">
            {WA_SVG}
            <span>Enquire on WhatsApp with Checklist</span>
          </a>
          <button type="button" id="modal-book-btn" class="button button--outline">
            <span>Enquire About This Service</span>
          </button>
        </div>
      </div>
    </dialog>

    <!-- Footer -->
    <footer class="site-footer">
      <div class="seva-prefooter">
        <div class="seva-prefooter-inner">
          <div>
            <h2>Can&rsquo;t Find Your Service?</h2>
            <p>Our Navghar Road desk handles custom compliance filings, document pre-checks, and same-day prints across Bhayander &amp; Mira Road.</p>
          </div>
          <div class="seva-prefooter-actions">
            <a class="button seva-prefooter-call" href="tel:+918369704457">
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
              <span>Call Now</span>
            </a>
            <a class="button seva-prefooter-wa" href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra,%20I%20would%20like%20to%20enquire%20about%20a%20service" target="_blank" rel="noopener noreferrer">
              {WA_SVG}
              <span>WhatsApp</span>
            </a>
          </div>
        </div>
      </div>

      <div class="footer-wrap">
        <div class="footer-main">
          <div class="footer-brand">
            <a class="brand" href="/digital-seva-kendra" aria-label="Sarathi Digital Seva Kendra home">
              <img
                class="brand-logo brand-logo--seva"
                src="01_icon_primary.png"
                alt="Sarathi Digital Seva Kendra emblem"
                width="52"
                height="52"
                loading="lazy"
              />
              <span class="brand-copy">
                <strong>Sarathi</strong>
                <small class="seva-brand-tagline">Digital Seva Kendra</small>
              </span>
            </a>
            <p class="footer-summary">
              Your neighbourhood digital facilitation centre in Bhayander East for transparent citizen documents, business registrations, student forms, and same-day printing.
            </p>
            <div class="seva-footer-social" aria-label="Quick contact channels">
              <a class="seva-footer-icon-btn" href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp">{WA_SVG}</a>
              <a class="seva-footer-icon-btn" href="tel:+918369704457" aria-label="Call +91 83697 04457">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
              </a>
              <a class="seva-footer-icon-btn" href="mailto:sarathidigitalsevakendra@gmail.com" aria-label="Email Sarathi Digital Seva Kendra">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
              </a>
              <a class="seva-footer-icon-btn" href="https://share.google/iWIPNvJLy2FVB1wBf" target="_blank" rel="noopener noreferrer" aria-label="Google Maps Location">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2a8 8 0 0 0-8 8c0 5.25 8 12 8 12s8-6.75 8-12a8 8 0 0 0-8-8zm0 11a3 3 0 1 1 0-6 3 3 0 0 1 0 6z"/></svg>
              </a>
            </div>
          </div>

          <div class="footer-col">
            <h3>Quick Links</h3>
            <ul class="footer-links">
              <li><a href="/digital-seva-kendra">Home</a></li>
              <li><a href="/digital-seva-kendra-services">Services ({total_services_count})</a></li>
              <li><a href="/digital-seva-kendra-services#packages">Startup Packages</a></li>
              <li><a href="/digital-seva-kendra-print">Print &amp; PVC Desk</a></li>
              <li><a href="/digital-seva-kendra-locations">Local Guides &amp; Areas</a></li>
              <li><a href="/digital-seva-kendra-contact#request-track">Enquiry &amp; Status</a></li>
              <li><a href="/digital-seva-kendra-contact#faq">Frequently Asked Questions</a></li>
            </ul>
          </div>

          <div class="footer-col">
            <h3>Top Services &amp; Legal</h3>
            <ul class="footer-links">
              <li><a href="/digital-seva-kendra-services?cat=citizen">PAN &amp; Aadhaar Guidance</a></li>
              <li><a href="/digital-seva-kendra-services?cat=business">Gumasta, Udyam &amp; GST</a></li>
              <li><a href="/digital-seva-kendra-services?cat=food">FSSAI &amp; FDA Licensing</a></li>
              <li><a href="/">Sarathi Smart Solutions (CCTV)</a></li>
              <li><a href="/privacy">Privacy Policy</a></li>
              <li><a href="/terms">Terms of Service</a></li>
              <li><a href="/cancellation-refund">Cancellation &amp; Refunds</a></li>
            </ul>
          </div>

          <div class="footer-col">
            <h3>Visit Our Walk-In Center</h3>
            <div class="seva-footer-reach-card">
              <p class="seva-footer-address">
                <strong>Sarathi Digital Seva Kendra</strong> (Co-located at <strong>Neelkanth Stationery</strong>)<br />
                Shop No. 14, Rashmi Laxmi, Subbalaxmi Sadan, Navghar Road, Chandan Park, Bhayander East, Maharashtra 401105
              </p>
              <p class="seva-footer-hours">Seva Desk: Mon–Sat 9:30 AM – 8:30 PM • Stationery: 9:00 AM – 10:00 PM</p>
              <div class="seva-footer-reach-actions">
                <a class="seva-footer-reach-btn" href="tel:+918369704457">Desk +91 83697 04457</a>
                <a class="seva-footer-reach-btn" href="tel:+919372148452">Print +91 93721 48452</a>
              </div>
              <a class="seva-footer-reach-btn seva-footer-reach-btn--map" href="https://share.google/iWIPNvJLy2FVB1wBf" target="_blank" rel="noopener noreferrer">Open Google Maps Pin &rarr;</a>
              <a class="seva-footer-email" href="mailto:sarathidigitalsevakendra@gmail.com">sarathidigitalsevakendra@gmail.com</a>
            </div>
          </div>
        </div>

        <div class="footer-bottom">
          <p>&copy; 2026 Sarathi Digital Seva Kendra &amp; Sarathi Smart Solutions. All rights reserved.</p>
          <p class="footer-note">All government logos and portal names are trademarks of their respective authorities. Regulated filings are documentation assistance only.</p>
        </div>
      </div>
    </footer>

    <!-- Mobile Sticky Bottom Action Bar (Screens <= 768px) -->
    <nav class="seva-mobile-bar" aria-label="Quick mobile actions">
      <a class="seva-mbar-action" href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra,%20I%20would%20like%20to%20enquire%20about%20your%20services" target="_blank" rel="noopener noreferrer">
        {WA_SVG}
        <span>WhatsApp</span>
      </a>
      <a class="seva-mbar-action" href="tel:+918369704457">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
        <span>Call Desk</span>
      </a>
      <a class="seva-mbar-action" href="https://share.google/iWIPNvJLy2FVB1wBf" target="_blank" rel="noopener noreferrer">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 2a8 8 0 0 0-8 8c0 5.25 8 12 8 12s8-6.75 8-12a8 8 0 0 0-8-8zm0 11a3 3 0 1 1 0-6 3 3 0 0 1 0 6z"/></svg>
        <span>Directions</span>
      </a>
      <a class="seva-mbar-action" href="/digital-seva-kendra-contact#request-track">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="m9 15 2 2 4-4"/></svg>
        <span>Enquire / Status</span>
      </a>
    </nav>

    <!-- Floating WhatsApp Action Button (FAB for Desktop / Large Viewports) -->
    <aside class="seva-fab-wrap" aria-label="Quick WhatsApp Contact">
      <a
        class="seva-fab"
        href="https://wa.me/918369704457?text=Hello%20Sarathi%20Digital%20Seva%20Kendra,%20I%20would%20like%20to%20enquire%20about%20your%20services"
        target="_blank"
        rel="noopener noreferrer"
        aria-label="Chat with Sarathi Digital Seva Kendra on WhatsApp"
        id="seva-whatsapp-fab"
      >
        {WA_SVG}
        <span class="seva-fab-text">WhatsApp Support</span>
      </a>
    </aside>

    <!-- Embedded Dataset for High-Speed Client Interactivity -->
    <script id="seva-data" type="application/json">
{json_dataset_str}
    </script>

    <!-- Interactive script for Service Finder, Modal, Tabs, Pagination & Tracker -->
    <script src="digital-seva-kendra.js" type="module"></script>
  </body>
</html>
"""

def extract_section(name):
    marker = f"<!-- SECTION:{name} -->"
    start = sections_bundle_html.index(marker)
    next_marker = sections_bundle_html.find("<!-- SECTION:", start + len(marker))
    return sections_bundle_html[start:next_marker] if next_marker != -1 else sections_bundle_html[start:]

def render_subpage_hero(crumb_label, heading, lead, primary_href, primary_label, wa_num=DESK_WA_NUMBER):
    return f"""
      <section class="seva-subpage-hero" aria-labelledby="subpage-title">
        <div class="seva-container">
          <nav class="seva-breadcrumb" aria-label="Breadcrumb">
            <a href="/digital-seva-kendra">Digital Seva Kendra</a>
            <span aria-hidden="true">&rsaquo;</span>
            <span>{html.escape(crumb_label)}</span>
          </nav>
          <h1 id="subpage-title">{html.escape(heading)}</h1>
          <p>{html.escape(lead)}</p>
          <div class="seva-subpage-actions">
            <a class="button button--primary seva-btn-saffron" href="{primary_href}">{html.escape(primary_label)} &rarr;</a>
            <a class="button seva-btn-wa-hero" href="https://wa.me/{wa_num}?text=Hello%20Sarathi%20Digital%20Seva%20Kendra,%20I%20would%20like%20to%20enquire%20about%20your%20services" target="_blank" rel="noopener noreferrer">{WA_SVG}<span>WhatsApp Now</span></a>
          </div>
        </div>
      </section>"""

sec_hero = extract_section("hero")
sec_disclaimer = extract_section("disclaimer")
sec_print_strip = extract_section("print_strip")
sec_popular = extract_section("popular")
sec_packages = extract_section("packages")
sec_services = extract_section("services")
sec_request_track = extract_section("request_track")
sec_reviews = extract_section("reviews")
sec_local_guides = extract_section("local_guides")
sec_how_it_works = extract_section("how_it_works")
sec_contact = extract_section("contact")
sec_faq = extract_section("faq")

print_catalog_section = f"""
      <section id="print-catalog" class="seva-section" aria-labelledby="print-catalog-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Complete Print &amp; Document Rate Card</span>
            <h2 id="print-catalog-title">All Printing, Xerox, Lamination &amp; PVC Card Services</h2>
            <p>Walk into Shop No. 14, Navghar Road or send PDFs/photos on WhatsApp for same-day pickup.</p>
          </div>
          <div class="seva-services-grid">
            {''.join(print_cards_html)}
          </div>
        </div>
      </section>"""

sec_print_how_it_works = """
      <section id="how-it-works" class="seva-section" aria-labelledby="how-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Fast Print Counter Workflow</span>
            <h2 id="how-title">How Our Print, Scan &amp; PVC Desk Works</h2>
            <p>Quick file sharing, clear per-page pricing, and clean finishing inside Neelkanth Stationery.</p>
          </div>

          <div class="seva-steps-grid">
            <div class="seva-step-card">
              <span class="seva-step-number">01</span>
              <h3>Send Files or Walk In</h3>
              <p>Share your PDF, Word document, or photo on WhatsApp (+91 93721 48452) or bring physical pages to Shop No. 14, Navghar Road, Bhayander East.</p>
            </div>
            <div class="seva-step-card">
              <span class="seva-step-number">02</span>
              <h3>Confirm Layout &amp; Finish</h3>
              <p>We check page count, B&amp;W or colour settings, single/double-sided layout, A4/A3 lamination pouches, or PVC card formatting and confirm the exact rate upfront.</p>
            </div>
            <div class="seva-step-card">
              <span class="seva-step-number">03</span>
              <h3>Same-Day Print &amp; Pickup</h3>
              <p>Your prints, photocopies, high-DPI scans, passport photos, or laminated PVC cards are prepared promptly for direct counter inspection and pickup.</p>
            </div>
          </div>
        </div>
      </section>"""

footer_shell_start = sections_bundle_html.index("<!-- SECTION:end_main -->") + len("<!-- SECTION:end_main -->")
shared_footer_and_scripts = sections_bundle_html[footer_shell_start:]

deliverables_section_html = """
      <section id="deliverables" class="seva-section seva-section--deliverables" aria-labelledby="deliverables-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Illustrative Sample Outputs</span>
            <h2 id="deliverables-title">What You Receive at Our Navghar Road Desk</h2>
            <p>Illustrative sample mockups showing our PVC smart-card prints, organised compliance folders, and same-day print outputs (no real IDs or official government seals shown).</p>
          </div>

          <div class="seva-deliverables-grid">
            <article class="seva-artifact-card">
              <div class="seva-artifact-preview seva-artifact-preview--pvc" aria-hidden="true">
                <div class="seva-mock-pvc">
                  <div class="seva-mock-pvc-bar">
                    <span>SAMPLE PVC CARD</span>
                    <span>CR80 • 86×54mm</span>
                  </div>
                  <div class="seva-mock-pvc-body">
                    <div class="seva-mock-avatar">
                      <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="8" r="4"/><path d="M4 20c1.8-4 14.2-4 16 0"/></svg>
                    </div>
                    <div class="seva-mock-lines">
                      <strong>Citizen Sample</strong>
                      <span>Ref: XXXX-XXXX-0000</span>
                      <span class="seva-mock-chip">Water-Resistant Print</span>
                    </div>
                  </div>
                </div>
              </div>
              <h3>PVC Smart Card Print Preview</h3>
              <p>Durable, wallet-sized CR80 PVC card prints from your PDF or digital ID copy with crisp edges and clean lamination finish.</p>
            </article>

            <article class="seva-artifact-card">
              <div class="seva-artifact-preview seva-artifact-preview--folder" aria-hidden="true">
                <div class="seva-mock-folder">
                  <div class="seva-mock-folder-tab">SAMPLE COMPLIANCE PACK</div>
                  <div class="seva-mock-folder-body">
                    <strong>Gumasta • Udyam • FSSAI</strong>
                    <ul>
                      <li><span>✓</span> KYC &amp; Address Proof Checked</li>
                      <li><span>✓</span> NIC / Business Code Matched</li>
                      <li><span>✓</span> Portal Acknowledgement Slip</li>
                    </ul>
                  </div>
                </div>
              </div>
              <h3>Business Compliance &amp; Document Folder</h3>
              <p>Structured pre-filing check so shop licences, Udyam, and FSSAI applications are submitted cleanly without avoidable rejections.</p>
            </article>

            <article class="seva-artifact-card">
              <div class="seva-artifact-preview seva-artifact-preview--print" aria-hidden="true">
                <div class="seva-mock-print">
                  <div class="seva-mock-print-top">
                    <span>SAME-DAY PRINT DESK</span>
                    <span class="seva-mock-status">Ready for Pickup</span>
                  </div>
                  <div class="seva-mock-print-rates">
                    <div><strong>₹3</strong><small>B&amp;W A4</small></div>
                    <div><strong>₹10</strong><small>Colour A4</small></div>
                    <div><strong>₹2</strong><small>Photocopy</small></div>
                  </div>
                  <p class="seva-mock-print-note">Send PDF / Photo on WhatsApp &rarr; Collect at Shop No. 14</p>
                </div>
              </div>
              <h3>Instant Scan / Print / Lamination</h3>
              <p>Fast laser printing, colour copies, A4/A3 heat lamination, passport photos, and high-DPI PDF scans ready the same day.</p>
            </article>
          </div>
        </div>
      </section>"""

why_sarathi_section_html = """
      <section id="why-sarathi" class="seva-section seva-why-band" aria-labelledby="why-sarathi-title">
        <div class="seva-container">
          <div class="seva-why-grid">
            <div class="seva-why-left">
              <span class="seva-why-kicker">Why Visit Us • Zero-Hassle One-Stop Desk</span>
              <h2 id="why-sarathi-title">Online Applications Meet Instant Print &amp; Stationery Support</h2>
              <p class="seva-why-lead">Skip the hassle of visiting a cyber cafe for your online forms and then hunting for a print shop for copies, photos, and lamination. Sarathi Digital Seva Kendra operates directly inside Neelkanth Stationery on Navghar Road. Whether you are registering a new business (Shop Act, Udyam MSME, FSSAI, GST) or updating personal IDs (PAN, Passport, Voter ID), our team verifies your documents, submits your forms online, and hands you crisp printed, laminated, or bound copies in one single visit.</p>
              <div class="seva-why-illustration">
                <img
                  src="assets/digital-seva/hero-digital-desk.svg"
                  alt="Illustrative digital facilitation desk showing portal application checklist and sample smart card"
                  width="560"
                  height="400"
                  loading="lazy"
                />
              </div>
            </div>
            <div class="seva-why-cards">
              <div class="seva-why-card">
                <span class="seva-why-icon" aria-hidden="true">01</span>
                <div>
                  <h3>Physical Centre on Navghar Road</h3>
                  <p>Walk into Shop No. 14, Chandan Park during operating hours for physical document review and instant printing.</p>
                </div>
              </div>
              <div class="seva-why-card">
                <span class="seva-why-icon" aria-hidden="true">02</span>
                <div>
                  <h3>Careful Document Handling</h3>
                  <p>We tell you what is needed before sharing copies—never share banking passwords or private OTPs in forms.</p>
                </div>
              </div>
              <div class="seva-why-card">
                <span class="seva-why-icon" aria-hidden="true">03</span>
                <div>
                  <h3>Clean Fee Transparency</h3>
                  <p>Assistance charges are stated upfront; statutory government fees are paid separately at exact actuals with receipts.</p>
                </div>
              </div>
              <div class="seva-why-card">
                <span class="seva-why-icon" aria-hidden="true">04</span>
                <div>
                  <h3>Thorough Pre-Submission Check</h3>
                  <p>Every form, photo size, and PDF attachment is verified before portal submission to minimise rejections.</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>"""

SEO_LANDING_PAGES = [
    {
        "slug": "maharashtra-certificates",
        "kicker": "Maharashtra State & Revenue (Aaple Sarkar)",
        "card_title": "Income, Caste & Domicile Certificates",
        "card_summary": "Aaple Sarkar form filling, self-declaration & document scanning for Income, Domicile, Caste & Non-Creamy Layer certificates.",
        "title": "Income, Caste & Domicile Certificate | Bhayandar East",
        "description": "Apply for Income, Caste, Non-Creamy Layer, Domicile & Nationality certificates in Bhayandar East. Complete document scanning, affidavit & printing at Navghar Rd.",
        "keywords": "income certificate bhayandar east, domicile certificate mira bhayandar, caste certificate non creamy layer navghar road, aaple sarkar kendra bhayandar",
        "heading": "Income, Caste, Domicile & Nationality Certificates in Bhayandar East",
        "lead": "Walk into Sarathi Digital Seva Kendra inside Neelkanth Stationery (Shop 14, Navghar Road) for end-to-end Aaple Sarkar portal form filling, document verification, scanning, affidavit drafting, and printed acknowledgement handover.",
        "wa_topic": "Income, Caste, Non-Creamy Layer or Domicile Certificate assistance",
        "cards": [
            {
                "tag": "Revenue & Tahsildar Filing",
                "title": "Income Certificate Assistance",
                "desc": "Assistance fee ₹350 (govt/statutory fee extra at actuals). Document check for salary/income proofs, self-declaration formatting, and portal upload.",
                "points": ["Income Tax Return / Form 16 / employer letter or affidavit prep", "Aadhaar, Ration Card & electricity bill scan formatting", "Portal receipt & acknowledgement printout at the counter"],
                "service_id": "17",
            },
            {
                "tag": "Residence & Education",
                "title": "Age, Nationality & Domicile",
                "desc": "Domicile (₹400) or combined Age, Nationality & Domicile (₹450) assistance with 15-year Maharashtra residence proof compilation.",
                "points": ["Birth certificate, school leaving (LC) & SSC marksheet scans", "Ration card, rent agreement / tax receipt or utility bills", "Pre-submission verification to avoid Tahsildar query returns"],
                "service_id": "19",
            },
            {
                "tag": "Reservation & Scholarships",
                "title": "Caste & Non-Creamy Layer (NCL)",
                "desc": "Caste Certificate (₹550) & Non-Creamy Layer Certificate (₹600) filing preparation with family genealogy & revenue proof scanning.",
                "points": ["Father/relative caste proof, old school records & 7/12 or revenue extract", "3-year income proof set for Non-Creamy Layer submissions", "PDF compression to exact Aaple Sarkar KB/DPI specifications"],
                "service_id": "21",
            },
        ],
        "checklist": [
            "Applicant Aadhaar card, passport-size photograph & specimen signature",
            "School Leaving Certificate (LC), Birth Certificate or SSC/HSC marksheet",
            "Current & past Maharashtra residence proofs (Electricity bill / Ration Card / Index II)",
            "Family income documents (Form 16 / salary slips / self-declaration) as applicable",
            "Self-declaration & supporting affidavit formatted cleanly on-site before upload",
        ],
        "faqs": [
            (
                "How much are the charges for Income, Domicile or Caste certificate assistance?",
                "Assistance charges are transparent and quoted upfront (e.g., Income Certificate ₹350, Domicile ₹400, Age/Nationality/Domicile ₹450, Caste ₹550, Non-Creamy Layer ₹600). Official Aaple Sarkar portal/stamp/affidavit fees are payable separately at actuals with official receipts.",
            ),
            (
                "Can you handle scanning, PDF resizing, and self-declaration printouts together?",
                "Yes. Because our Digital Seva Desk operates inside Neelkanth Stationery on Navghar Road, we scan, resize to portal limits, prepare declarations, upload forms, and print your acknowledgement receipt in one visit.",
            ),
            (
                "Who grants final approval for Aaple Sarkar certificates?",
                "We provide accurate documentation preparation, scanning, and portal submission assistance. Verification and final issuance remain strictly with the Tahsildar / Sub-Divisional Magistrate / Competent Authority.",
            ),
        ],
        "related": ["gazette-affidavit-services", "pcc-rent-agreement", "property-7-12-records"],
    },
    {
        "slug": "gazette-affidavit-services",
        "kicker": "Name Change & Legal Documentation",
        "card_title": "Gazette Name Change & Affidavits",
        "card_summary": "Maharashtra Gazette (Rajpatra) name change filing prep, birth/marriage correction documentation & affidavit drafting.",
        "title": "Maharashtra Gazette Name Change & Affidavit | Bhayandar East",
        "description": "Fast Maharashtra Gazette name change, birth/marriage certificate correction & legal affidavits at Sarathi Digital Seva Kendra, Neelkanth Stationery, Bhayandar.",
        "keywords": "maharashtra gazette name change bhayandar east, name change affidavit navghar road, birth marriage certificate correction bhayandar",
        "heading": "Maharashtra Gazette Name Change & Affidavit Assistance in Bhayandar East",
        "lead": "Need a name change in the Maharashtra Government Gazette (Rajpatra), an educational gap or spelling-correction affidavit, or birth/marriage certificate documentation? Visit Shop No. 14 inside Neelkanth Stationery, Navghar Road.",
        "wa_topic": "Maharashtra Gazette Name Change or Affidavit documentation assistance",
        "cards": [
            {
                "tag": "Rajpatra Publication Prep",
                "title": "Maharashtra Gazette Name Change",
                "desc": "Complete Gazette documentation package starting from ₹2,200 (government publication, notary & newspaper fees extra at actuals).",
                "points": ["DGPS portal registration & applicant proforma preparation", "Post-marriage, spelling correction & surname change support", "Digital tracking printout & Gazette PDF printing/lamination"],
                "service_id": "23",
            },
            {
                "tag": "Drafting & Printout",
                "title": "Name, Gap & General Affidavits",
                "desc": "Name change affidavit (₹500), educational gap affidavit (₹500), or general affidavit drafting (starting ₹350); stamp paper & notary charges extra.",
                "points": ["Structured bilingual/English draft preparation before printing", "Address, date-of-birth, surname & college gap declarations", "Clear printouts ready for stamp paper & notarization"],
                "service_id": "24",
            },
            {
                "tag": "Civil Registration Prep",
                "title": "Marriage & Certificate Correction Prep",
                "desc": "Marriage registration application assistance (starting ₹1,200) and birth/certificate spelling correction file compilation.",
                "points": ["Couple, witness & venue proof checklist verification", "Scanned annexures for MBMC / municipal submissions", "Note: Legal representation is not included; strictly documentation help"],
                "service_id": "27",
            },
        ],
        "checklist": [
            "Old name ID proof (Aadhaar, PAN, Passport, or School Leaving Certificate)",
            "Exact spelling of proposed new name / reason for correction",
            "Passport-size photos + marriage certificate (if post-marriage name change)",
            "Supporting notification / newspaper or affidavit text (where applicable)",
        ],
        "faqs": [
            (
                "Do you provide notarization or legal representation?",
                "No. Our desk handles accurate drafting, proforma preparation, scanning, and DGPS Gazette portal submission assistance. Stamp paper, notary attestation, newspaper ads, and official government Gazette fees are extra at actuals, and we do not provide court/legal representation.",
            ),
            (
                "How long does Maharashtra Gazette publication usually take?",
                "Our team prepares and submits your application promptly once documents and fees are ready; official Gazette publication timelines depend on the Directorate of Government Printing & Stationery (DGPS) queue.",
            ),
            (
                "Can I get my published Gazette certificate printed and laminated at your centre?",
                "Yes. Once published on the DGPS portal, we download, print multiple crisp copies, and thermally laminate your Gazette page right at Neelkanth Stationery.",
            ),
        ],
        "related": ["maharashtra-certificates", "pcc-rent-agreement", "utility-ration-irctc"],
    },
    {
        "slug": "property-7-12-records",
        "kicker": "Land, Revenue & Society Records",
        "card_title": "7/12 Extract (Satbara), 8A & Property Card",
        "card_summary": "Digitally signed 7/12 Satbara, 8A extracts, property card prints, property tax name-change & Society NOC drafting.",
        "title": "7/12 Extract (Satbara), 8A & Property Card | Bhayandar East",
        "description": "Get digitally signed 7/12 extract (Satbara), 8A & Maharashtra property card prints instantly at Neelkanth Stationery, Navghar Road, Bhayandar East.",
        "keywords": "7/12 extract satbara bhayandar east, 8a property card print navghar road, mahabhulekh bhayandar, property tax name change mira bhayandar",
        "heading": "7/12 Extract (Satbara), 8A & Property Card Services in Bhayandar East",
        "lead": "Retrieve and print digitally signed Maharashtra 7/12 (Satbara) extracts, 8A Khata extracts, and Property Cards (PR Cards) at Neelkanth Stationery, Navghar Road—plus assistance with property name-change drafting and indexed PDF folders.",
        "wa_topic": "7/12 Satbara, 8A, Property Card print or property document assistance",
        "cards": [
            {
                "tag": "Mahabhulekh Digital Print",
                "title": "Digitally Signed 7/12, 8A & Property Card",
                "desc": "Walk-in retrieval and crisp laser printout assistance using your District, Taluka, Village, and Survey/CTS number (official portal fee extra at actuals).",
                "points": ["Digitally signed 7/12 Satbara & 8A extracts from portal", "Urban CTS / Property Card retrieval & hard-copy printouts", "QR-verifiable colour or B&W printouts & optional lamination"],
            },
            {
                "tag": "MBMC & Society Drafting",
                "title": "Property Tax Name-Change & Society NOC",
                "desc": "Property tax / name-change application drafting (₹650) and Society NOC / share-certificate transfer request letters (starting ₹450).",
                "points": ["MBMC property tax transfer form & enclosure checklist", "Indexing Index-II, sale agreement & society NOC drafts", "Formatted typed letters ready for society committee submission"],
                "service_id": "28",
            },
            {
                "tag": "Archive & Compliance",
                "title": "Indexed Property Scanning & MahaRERA",
                "desc": "High-DPI property file scanning into bookmarked PDF folders (starting ₹750) and MahaRERA agent documentation assistance.",
                "points": ["Legal/A4 multi-page sale deed & chain agreement scanning", "Size-optimized PDFs for bank home loans or legal review", "MahaRERA new registration & renewal filing support"],
                "service_id": "84",
            },
        ],
        "checklist": [
            "District, Taluka, Village / Ward name and Survey No. / Gat No. / CTS No.",
            "Registered Sale Deed / Index II copy (for name-change or scanning jobs)",
            "Society share certificate & previous owner/buyer KYC (for MBMC tax / NOC drafts)",
            "Applicant ID proof and mobile number for portal OTP where required",
        ],
        "faqs": [
            (
                "What details should I bring to print a digitally signed 7/12 extract or Property Card?",
                "Bring your District, Taluka, Village/City Survey Office name, and exact Survey Number / Gat Number / CTS Number. Knowing the owner name also helps verify the correct record quickly.",
            ),
            (
                "Can you scan thick old property agreements and chain documents without damaging them?",
                "Yes. We scan A4 and legal-size property deeds at Shop No. 14 and compile them into clean, single or indexed PDF files ready for banks or housing societies.",
            ),
            (
                "Do you process legal property title mutations directly?",
                "We assist with retrieving digitally signed records, property document scanning, Society NOC drafting, and MBMC tax name-change application preparation. Official revenue mutations and legal title opinions remain with the Revenue Department / legal counsel.",
            ),
        ],
        "related": ["pcc-rent-agreement", "maharashtra-certificates", "utility-ration-irctc"],
    },
    {
        "slug": "rto-driving-license-services",
        "kicker": "Parivahan & RTO Documentation",
        "card_title": "Driving License & RTO Services",
        "card_summary": "Learner & Permanent Driving License form filling, DL renewal, address change & RC transfer paperwork.",
        "title": "Driving License, Learner & RC Transfer | Bhayandar East",
        "description": "Apply for Learner & Permanent Driving License, DL renewal, address change & RC transfer in Bhayandar East. Includes form filling, slot booking & printouts.",
        "keywords": "driving license apply bhayandar east, learner license slot booking navghar road, rc transfer mira bhayandar, parivahan assistance bhayandar",
        "heading": "Driving License, Learner Licence & RC Transfer in Bhayandar East",
        "lead": "Skip confusing Parivahan portal errors. Get clean online form filling, document scanning, RTO slot booking, and printed application sets for Learner Licences, Permanent DLs, renewals, and vehicle RC transfers in Bhayandar East.",
        "wa_topic": "Driving License, Learner Licence or RC Transfer assistance",
        "cards": [
            {
                "tag": "Parivahan Portal Filing",
                "title": "Learner & Permanent Driving License",
                "desc": "Online application assistance (₹550; official Parivahan / RTO fees extra at actuals) covering LL, permanent DL, renewal & address change.",
                "points": ["Aadhaar-based or non-Aadhaar Parivahan form & photo/sign upload", "Form 1 / 1A medical guidance & RTO test slot selection", "Printed application slip, Form 2/4 & fee receipt folder"],
                "service_id": "13",
            },
            {
                "tag": "Vehicle Ownership Transfer",
                "title": "2-Wheeler & 4-Wheeler RC Transfer",
                "desc": "Documentation & portal prep for two-wheeler (₹1,000) and four-wheeler (starting ₹1,800) ownership transfer & Form 29/30 preparation.",
                "points": ["Buyer/seller KYC, insurance & PUC validation before filing", "Form 29 & Form 30 neat printouts + Parivahan upload", "Chassis/engine pencil print checklist & submission folder"],
                "service_id": "14",
            },
            {
                "tag": "Clearance & Hypothecation",
                "title": "Vehicle NOC & HP Termination",
                "desc": "Inter-state NOC or loan hypothecation termination (Form 35 + Bank NOC) application preparation starting from ₹800.",
                "points": ["Bank Form 35 & loan closure NOC document verification", "Parivahan application entry & statutory fee challan print", "Reminder for mandatory physical RTO inspection where required"],
                "service_id": "16",
            },
        ],
        "checklist": [
            "Aadhaar card (with mobile linked for Parivahan OTP) & PAN / Age proof",
            "Passport-size photo + signature on white paper for exact-spec scanning",
            "Valid Motor Insurance, PUC & Original RC (for RC transfer or HP cancellation)",
            "Form 35 & Bank NOC (for loan hypothecation removal)",
        ],
        "faqs": [
            (
                "Do I still need to visit the RTO for the driving test or biometric?",
                "Yes. While we handle the online Parivahan application, document uploads, fee payment guidance, and slot booking, the applicant must appear in person at the designated RTO (e.g., Thane / Vasai-Virar) for mandatory driving tests or physical checks where required.",
            ),
            (
                "Are government RTO challan fees included in ₹550?",
                "No. ₹550 is our transparent documentation and portal assistance fee. Official Parivahan/RTO statutory fees are paid separately at exact actuals with official receipts.",
            ),
            (
                "Can you print Form 29, Form 30, and my Learner application on the spot?",
                "Yes. All required RTO forms, fee challans, and photocopies of RC, insurance, and KYC are printed immediately at Neelkanth Stationery.",
            ),
        ],
        "related": ["pcc-rent-agreement", "utility-ration-irctc", "health-senior-citizen-cards"],
    },
    {
        "slug": "health-senior-citizen-cards",
        "kicker": "Health ID & Senior Citizen Support",
        "card_title": "Ayushman, ABHA & Senior Citizen Cards",
        "card_summary": "Ayushman Bharat Health Card, ABHA ID & Maharashtra Senior Citizen Card assistance plus durable PVC card printouts.",
        "title": "Ayushman Card, ABHA & Senior Citizen Card | Bhayandar East",
        "description": "Register for Ayushman Bharat Health Card, ABHA ID & Maharashtra Senior Citizen Card at Sarathi Digital Seva Kendra, Navghar Rd. Instant PVC card printing.",
        "keywords": "ayushman card bhayandar east, abha health id navghar road, senior citizen card maharashtra bhayandar, pvc card printing chandan park",
        "heading": "Ayushman Card, ABHA ID & Senior Citizen Card Assistance in Bhayandar East",
        "lead": "Get patient, guided help checking eligibility and registering for Ayushman Bharat Health Cards (PM-JAY), ABHA Health IDs, and Maharashtra Senior Citizen Certificates at Shop No. 14, Navghar Road—with crisp wallet-sized PVC card printing.",
        "wa_topic": "Ayushman Card, ABHA Health ID or Senior Citizen Card assistance",
        "cards": [
            {
                "tag": "Aaple Sarkar Citizen Card",
                "title": "Maharashtra Senior Citizen Certificate",
                "desc": "End-to-end Aaple Sarkar portal form preparation & document upload (₹300 assistance fee; official statutory fees extra at actuals).",
                "points": ["Age verification (60+/65+ as per scheme), Aadhaar & photo upload", "Application tracking & certificate download on approval", "Printed & laminated certificate + optional PVC-style pocket card"],
                "service_id": "22",
            },
            {
                "tag": "National Health Portal",
                "title": "Ayushman Bharat (PM-JAY) & ABHA ID",
                "desc": "Walk-in assistance to verify Ration/SECC eligibility for Ayushman Card and generate your 14-digit ABHA Health ID.",
                "points": ["Aadhaar/Ration eligibility lookup on official portal", "14-digit ABHA number & QR creation with customer OTP", "High-resolution card download ready for printing or PVC card"],
            },
            {
                "tag": "Same-Day Counter Print",
                "title": "Wallet PVC Card Printing & Lamination",
                "desc": "Durable CR80 PVC-style card printing (₹100/card) and thermal lamination for customer-downloaded health and citizen cards.",
                "points": ["Water-resistant 86×54mm wallet card print at Neelkanth Stationery", "Clearly printed from customer-downloaded official PDF", "Ideal for senior citizens needing sturdy pocket copies"],
                "service_id": "7",
            },
        ],
        "checklist": [
            "Aadhaar card & active Aadhaar-linked mobile number for portal OTP",
            "Age proof (Birth Certificate / School Leaving / Passport / PAN) for Senior Citizen Certificate",
            "Ration card details (for Ayushman PM-JAY family eligibility lookup)",
            "Recent passport-size photograph & local residence proof",
        ],
        "faqs": [
            (
                "Everyone aged 60+ gets Ayushman Card automatically, or does eligibility depend on scheme rules?",
                "Eligibility for Ayushman Bharat (PM-JAY / Vaya Vandana categories) is governed by official NHA/government criteria (e.g., SECC/Ration categories or 70+ senior citizen expansion where applicable). We check your status live on the official portal before proceeding.",
            ),
            (
                "Is your PVC card an official government-dispatched card?",
                "No. Our ₹100 PVC card service prints a durable wallet card directly from your downloaded official PDF/e-card for convenient daily carrying, and is never represented as a government-dispatched smart card.",
            ),
            (
                "Can family members bring a senior citizen's papers or does the applicant need to visit?",
                "Most steps use Aadhaar OTP or verified documents; for biometric/in-person verification or comfortable desk seating, morning hours (9:30 AM – 12:30 PM) at Shop No. 14 are ideal.",
            ),
        ],
        "related": ["pf-epfo-jeevan-pramaan", "maharashtra-certificates", "utility-ration-irctc"],
    },
    {
        "slug": "pcc-rent-agreement",
        "kicker": "Police Clearance & Leave & Licence",
        "card_title": "Police Clearance (PCC) & Rent Agreement",
        "card_summary": "Maharashtra Police Clearance (PCC), tenant police verification & registered online rent agreement document prep.",
        "title": "Police Clearance (PCC) & Online Rent Agreement | Bhayandar",
        "description": "Apply for Maharashtra Police Clearance Certificate (PCC), tenant verification & registered online rent agreement at Neelkanth Stationery, Bhayandar East.",
        "keywords": "police clearance certificate pcc bhayandar east, online rent agreement navghar road, tenant verification mira bhayandar, leave and licence bhayandar",
        "heading": "Police Clearance Certificate (PCC) & Rent Agreement Assistance in Bhayandar East",
        "lead": "Need a Maharashtra Police Clearance Certificate (PCC) for employment, visa, or security jobs—or preparing a Leave & Licence rent agreement and tenant police intimation in Mira-Bhayandar? Get clean documentation help at Shop No. 14, Navghar Road.",
        "wa_topic": "Police Clearance Certificate (PCC) or Rent Agreement preparation",
        "cards": [
            {
                "tag": "Employment, Passport & Visa",
                "title": "Police Clearance & Verification Prep",
                "desc": "Online application assistance (₹400; official police portal fee extra at actuals) for employment PCC, character verification & tenant intimation.",
                "points": ["PCS Maharashtra portal entry & employer request letter scan", "Mira-Bhayandar / Thane tenant verification form & annexure upload", "Acknowledgement slip print for your local police station visit"],
                "service_id": "12",
            },
            {
                "tag": "IGR Leave & Licence Prep",
                "title": "Online Rent Agreement Data Prep",
                "desc": "Structured Leave & Licence data-preparation assistance (starting ₹700) & document checklist (₹550); stamp duty & registration charges extra.",
                "points": ["Owner, tenant & 2 witness KYC verification before draft entry", "Monthly rent, deposit, lock-in & fixture clause preparation", "Draft review printout prior to authorized biometric e-registration"],
                "service_id": "80",
            },
            {
                "tag": "Housing Society Support",
                "title": "Society NOC & Moving-In File",
                "desc": "Complete tenant move-in folder including Society NOC request letter (starting ₹450), Aadhaar/PAN photocopies, and passport photos.",
                "points": ["Formatted society intimation & tenant undertaking letters", "Immediate colour/B&W printouts & spiral/folder binding", "Accepted workflow support for housing societies across Bhayandar & Mira Road"],
                "service_id": "82",
            },
        ],
        "checklist": [
            "Passport / Aadhaar / PAN + employment or purpose letter (for PCC)",
            "Owner & Tenant Aadhaar + PAN + 2 Witness Aadhaar/PAN details (for Rent Agreement)",
            "Flat Index II / Electricity Bill / Share Certificate copy (property address proof)",
            "Passport-size photographs & security deposit / rent schedule terms",
        ],
        "faqs": [
            (
                "What fees apply for a registered Online Rent Agreement?",
                "Our assistance fee for Leave & Licence data preparation starts at ₹700 (checklist prep ₹550). Government stamp duty, registration fee, DHC, and authorized biometric/e-registration charges are payable separately at exact actuals.",
            ),
            (
                "Does Police Verification require a physical police station visit?",
                "Depending on Mira-Bhayandar / Maharashtra Police procedures, applicants may be called for physical document verification after online submission. We print your full uploaded file so you walk in prepared.",
            ),
            (
                "Can you prepare both the Rent Agreement draft and the Tenant Police Verification together?",
                "Yes. Many tenants and landlords prepare their Leave & Licence file and tenant intimation form together at our Navghar Road desk to satisfy housing society requirements quickly.",
            ),
        ],
        "related": ["property-7-12-records", "gazette-affidavit-services", "maharashtra-certificates"],
    },
    {
        "slug": "pf-epfo-jeevan-pramaan",
        "kicker": "EPFO & Pensioner Support",
        "card_title": "PF Withdrawal, UAN KYC & Jeevan Pramaan",
        "card_summary": "EPFO PF claim filing help, UAN activation, bank/PAN KYC seeding & Jeevan Pramaan pensioner certificate printouts.",
        "title": "PF Withdrawal, UAN KYC & Jeevan Pramaan | Bhayandar East",
        "description": "Get help with EPFO PF claim withdrawal, UAN activation, KYC updates & biometric Jeevan Pramaan life certificates in Bhayandar East at Sarathi Digital Seva.",
        "keywords": "pf withdrawal assistance bhayandar east, epfo uan kyc update navghar road, jeevan pramaan life certificate bhayandar, pf claim help mira road",
        "heading": "EPFO PF Withdrawal, UAN KYC & Jeevan Pramaan Assistance in Bhayandar East",
        "lead": "Stuck with UAN activation, bank/PAN KYC mismatch, Form 19/10C/31 PF claim preparation, or annual pensioner Jeevan Pramaan submission? Visit Sarathi Digital Seva Kendra inside Neelkanth Stationery for guided assistance—never share passwords permanently.",
        "wa_topic": "EPFO PF Withdrawal, UAN KYC or Jeevan Pramaan assistance",
        "cards": [
            {
                "tag": "Member Portal Guidance",
                "title": "PF Withdrawal & Transfer Prep",
                "desc": "Guided preparation for Form 31 (advance), Form 19/10C (full settlement), and Form 13 (old-to-new PF transfer) with pre-check.",
                "points": ["Date-of-exit, service history & cancelled cheque scan formatting", "UAN activation & passbook balance printout at the counter", "Pre-check to catch father name or DOB mismatches before claim"],
            },
            {
                "tag": "KYC & Compliance",
                "title": "UAN KYC & Employer EPFO/ESIC",
                "desc": "Assisted seeding of Bank Account, IFSC, PAN & Aadhaar KYC on UAN—plus Employer EPFO Registration (₹2,200) for businesses.",
                "points": ["Cancelled cheque / passbook PDF resized to EPFO portal rules", "Tracking employer digital approval status on member portal", "New company EPFO & ESIC registration packages available"],
                "service_id": "49",
            },
            {
                "tag": "Senior Pensioners",
                "title": "Jeevan Pramaan Certificate Support",
                "desc": "Respectful walk-in help preparing PPO details, Aadhaar verification, and downloading/printing Digital Life Certificate receipts.",
                "points": ["PPO number, bank account & pension sanctioning details check", "Step-by-step guidance for Jeevan Pramaan Digital Life Certificate", "Multiple crisp printouts & lamination for pensioner bank records"],
            },
        ],
        "checklist": [
            "12-digit UAN & Aadhaar-registered active mobile number (for EPFO OTP)",
            "Cancelled cheque or bank passbook front page + PAN card",
            "Employer exit date updated (required for Form 19/10C full settlement)",
            "PPO Number, Aadhaar card & bank passbook (for Jeevan Pramaan pensioners)",
        ],
        "faqs": [
            (
                "Will I need to share my UAN password or OTP permanently?",
                "No. All portal logins happen right in front of you during your visit using one-time OTPs verified on your own phone—never enter passwords or bank PINs into our online enquiry forms.",
            ),
            (
                "Why do EPFO PF claims commonly get rejected?",
                "Common reasons include blurred passbook/cheque images, unapproved bank/PAN KYC, missing date of exit, or Aadhaar name/DOB mismatch. We run a pre-check on your profile before helping file the claim.",
            ),
            (
                "Do you also assist businesses in Bhayandar East with new EPFO/ESIC codes?",
                "Yes. Companies, clinics, and commercial establishments can enquire for our EPFO Employer Registration (₹2,200) and combined EPFO + ESIC Package (₹4,000) assistance.",
            ),
        ],
        "related": ["health-senior-citizen-cards", "utility-ration-irctc", "maharashtra-certificates"],
    },
    {
        "slug": "utility-ration-irctc",
        "kicker": "Ration Card, Electricity & Travel",
        "card_title": "Ration Card, Electricity Bill & IRCTC",
        "card_summary": "Ration Card member updates, Adani/MSEDCL electricity bill name-change prep, FASTag recharge & IRCTC ticket printouts.",
        "title": "Ration Card, Adani Bill Name Change & IRCTC | Bhayandar",
        "description": "Update Ration Card members, Adani electricity bill name change, Fastag recharge & authorized IRCTC train ticket booking on Navghar Rd, Bhayandar East.",
        "keywords": "ration card update bhayandar east, adani electricity bill name change navghar road, irctc ticket booking bhayandar, fastag recharge chandan park",
        "heading": "Ration Card, Electricity Bill Name Change & Utility Desk in Bhayandar East",
        "lead": "One local counter on Navghar Road for everyday household paperwork: Ration Card member additions/corrections, Adani & MSEDCL electricity bill name-change forms, FASTag KYC/recharge assistance, and IRCTC rail ticket preparation & printouts.",
        "wa_topic": "Ration Card update, Electricity Bill Name Change, FASTag or IRCTC ticket assistance",
        "cards": [
            {
                "tag": "Food & Civil Supplies",
                "title": "Ration Card Update Assistance",
                "desc": "Documentation prep & portal submission help for adding/deleting family members, address updates, or e-Ration downloads.",
                "points": ["RCMS / Aaple Sarkar form filling & annexure scanning", "Marriage certificate / birth certificate attachment prep", "Printed e-Ration card copy & thermal lamination at the counter"],
            },
            {
                "tag": "Adani & MSEDCL",
                "title": "Electricity Bill Name Change & FASTag",
                "desc": "Form preparation and document scanning for Adani Electricity / Mahavitaran consumer name transfer, plus FASTag recharge & KYC help.",
                "points": ["Index II / Sale Agreement, Society NOC & old bill scanning", "Online consumer name-change request submission & receipt print", "FASTag vehicle RC/KYC update guidance & instant wallet top-up help"],
            },
            {
                "tag": "Rail & Travel Print Desk",
                "title": "IRCTC Train Ticket Assistance",
                "desc": "Walk-in assistance for IRCTC route/berth search, passenger booking entry (statutory/portal charges extra at actuals), and crisp ticket printouts.",
                "points": ["Tatkal/general planning & senior citizen berth preference check", "Official e-ticket SMS & laser printout with PNR details", "Immediate WhatsApp PDF copy plus hard-copy printout at Shop No. 14"],
            },
        ],
        "checklist": [
            "Existing Ration Card, Aadhaar of all members & birth/marriage proof (for Ration updates)",
            "Latest Adani/MSEDCL electricity bill, Index II / Sale Deed & Society NOC (for bill name change)",
            "Vehicle RC & mobile number (for FASTag KYC / recharge help)",
            "Passenger names, exact age, travel date & ID details (for IRCTC rail ticket assistance)",
        ],
        "faqs": [
            (
                "How are charges handled for IRCTC tickets, FASTag, and electricity bill forms?",
                "Our service assistance charge is clearly stated before processing. Actual ticket fares, FASTag recharge amounts, or utility/portal convenience charges are always separate at exact actuals with official receipts.",
            ),
            (
                "What papers are required for an Adani Electricity bill name change in Mira-Bhayandar?",
                "Typically you need the latest paid electricity bill, registered Sale Deed / Index II copy, Housing Society NOC (if applicable), and the new owner's Aadhaar and PAN card.",
            ),
            (
                "Can I walk into Neelkanth Stationery just to print my e-Ration card or train ticket?",
                "Yes. You can forward your PDF over WhatsApp (+91 93721 48452) or walk straight to Shop No. 14 on Navghar Road for instant B&W (₹3) or colour (₹10) prints and lamination.",
            ),
        ],
        "related": ["pcc-rent-agreement", "rto-driving-license-services", "property-7-12-records"],
    },
]

SEO_PAGE_BY_SLUG = {item["slug"]: item for item in SEO_LANDING_PAGES}


def render_seo_landing_body(spec):
    cards_html = []
    for card in spec["cards"]:
        points_html = "".join(f"<li>{html.escape(pt)}</li>" for pt in card["points"])
        wa_msg = urllib.parse.quote(
            f"Hello Sarathi Digital Seva Kendra, I need assistance with {card['title']} in Bhayander East. Please guide on documents and fees."
        )
        details_btn = ""
        if card.get("service_id"):
            details_btn = (
                f'<button type="button" class="button button--outline seva-btn-details" '
                f'data-service-id="{card["service_id"]}">View Checklist</button>'
            )
        cards_html.append(
            f"""
            <article class="seva-seo-card">
              <span class="seva-guide-kicker">{html.escape(card["tag"])}</span>
              <h3>{html.escape(card["title"])}</h3>
              <p>{html.escape(card["desc"])}</p>
              <ul>{points_html}</ul>
              <div class="seva-seo-card-actions">
                {details_btn}
                <a class="button button--primary" href="https://wa.me/918369704457?text={wa_msg}" target="_blank" rel="noopener noreferrer">{WA_SVG}<span>Enquire</span></a>
              </div>
            </article>"""
        )

    checklist_html = "".join(f"<li>{html.escape(item)}</li>" for item in spec["checklist"])

    faqs_html = []
    for q, a in spec["faqs"]:
        faqs_html.append(
            f"""
            <details class="seva-faq-item">
              <summary class="seva-faq-question">
                <span>{html.escape(q)}</span>
                <span class="seva-faq-toggle" aria-hidden="true">+</span>
              </summary>
              <div class="seva-faq-answer">
                <p>{html.escape(a)}</p>
              </div>
            </details>"""
        )

    crosslinks_html = []
    for rel_slug in spec["related"]:
        rel = SEO_PAGE_BY_SLUG[rel_slug]
        crosslinks_html.append(
            f'<a class="seva-seo-crosslink-pill" href="/{rel["slug"]}">{html.escape(rel["card_title"])} &rarr;</a>'
        )
    crosslinks_html.append(
        f'<a class="seva-seo-crosslink-pill" href="/digital-seva-kendra-services">Browse All {total_services_count} Services &rarr;</a>'
    )
    crosslinks_html.append(
        '<a class="seva-seo-crosslink-pill" href="/digital-seva-kendra-print">Xerox, Scan &amp; PVC Print &rarr;</a>'
    )

    hero_wa = urllib.parse.quote(
        f"Hello Sarathi Digital Seva Kendra, I would like help with {spec['wa_topic']}."
    )

    return f"""
      <section class="seva-subpage-hero" aria-labelledby="subpage-title">
        <div class="seva-container">
          <nav class="seva-breadcrumb" aria-label="Breadcrumb">
            <a href="/digital-seva-kendra">Digital Seva Kendra</a>
            <span aria-hidden="true">&rsaquo;</span>
            <a href="/digital-seva-kendra-locations">Service Guides</a>
            <span aria-hidden="true">&rsaquo;</span>
            <span>{html.escape(spec["card_title"])}</span>
          </nav>
          <h1 id="subpage-title">{html.escape(spec["heading"])}</h1>
          <p>{html.escape(spec["lead"])}</p>
          <div class="seva-subpage-actions">
            <a class="button button--primary seva-btn-saffron" href="https://wa.me/918369704457?text={hero_wa}" target="_blank" rel="noopener noreferrer">{WA_SVG}<span>WhatsApp for Assistance</span></a>
            <a class="button seva-btn-wa-hero" href="tel:+918369704457">Call +91 83697 04457</a>
          </div>
        </div>
      </section>

      <section class="seva-section" aria-labelledby="seo-services-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">{html.escape(spec["kicker"])}</span>
            <h2 id="seo-services-title">What We Help Prepare &amp; Submit</h2>
            <p>Transparent assistance fees stated upfront; government, stamp, notary, and portal statutory fees remain extra at exact actuals with official receipts.</p>
          </div>
          <div class="seva-seo-cards-grid">
            {''.join(cards_html)}
          </div>
        </div>
      </section>

      <section class="seva-section seva-section--guides" aria-labelledby="seo-checklist-title">
        <div class="seva-container">
          <div class="seva-seo-checklist-box">
            <div>
              <span class="seva-guide-kicker">Pre-Visit Document Prep</span>
              <h2 id="seo-checklist-title">What to Bring to Navghar Road</h2>
              <ul>{checklist_html}</ul>
            </div>
            <div class="seva-seo-walkin-card">
              <h3>One-Stop Counter Inside Neelkanth Stationery</h3>
              <p><strong>Shop No. 14, Rashmi Laxmi, Subbalaxmi Sadan</strong>, Navghar Road, Chandan Park, Bhayandar East (5–7 mins from Bhayander East Station).</p>
              <p>On-site high-DPI scanning, KB resizing, B&amp;W/colour printing, passport photos, lamination &amp; folders ready in one visit. <em>Note: Documentation assistance only; approvals stay with the official authority.</em></p>
              <a class="button button--outline" href="/digital-seva-kendra-contact#request-track">Request Assistance or Ask Status &rarr;</a>
            </div>
          </div>
        </div>
      </section>

      <section class="seva-section" aria-labelledby="seo-faq-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">Common Questions</span>
            <h2 id="seo-faq-title">Frequently Asked Questions</h2>
          </div>
          <div class="seva-faq-accordion">
            {''.join(faqs_html)}
          </div>

          <div class="seva-seo-crosslinks" aria-label="Related service guides">
            {''.join(crosslinks_html)}
          </div>
        </div>
      </section>"""


def build_seo_extra_schema(spec):
    canonical_url = f"__SITE_URL__/{spec['slug']}"
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Sarathi Digital Seva Kendra",
                "item": "__SITE_URL__/digital-seva-kendra",
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": "Service Guides",
                "item": "__SITE_URL__/digital-seva-kendra-locations",
            },
            {
                "@type": "ListItem",
                "position": 3,
                "name": spec["card_title"],
                "item": canonical_url,
            },
        ],
    }
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in spec["faqs"]
        ],
    }
    return (
        '<script type="application/ld+json">\n'
        + json.dumps([breadcrumb, faq_schema], ensure_ascii=False, indent=2)
        + "\n    </script>"
    )


seo_guide_cards_markup = []
for spec in SEO_LANDING_PAGES:
    seo_guide_cards_markup.append(
        f"""
            <article class="seva-seo-guide-card">
              <span class="seva-guide-kicker">{html.escape(spec["kicker"])}</span>
              <h3>{html.escape(spec["card_title"])}</h3>
              <p>{html.escape(spec["card_summary"])}</p>
              <a class="seva-seo-guide-link" href="/{spec["slug"]}">View Checklist &amp; Details &rarr;</a>
            </article>"""
    )

sec_dedicated_seo_guides = f"""
      <section id="specialized-guides" class="seva-section seva-section--guides" aria-labelledby="specialized-guides-title">
        <div class="seva-container">
          <div class="section-heading">
            <span class="tag-core">CSC, Aaple Sarkar &amp; Utility Guides</span>
            <h2 id="specialized-guides-title">Dedicated Service Guides for Bhayandar East</h2>
            <p>Explore focused document checklists and local desk assistance for Maharashtra certificates, RTO, property records, EPFO, health cards, and daily utilities.</p>
          </div>
          <div class="seva-seo-guides-grid">
            {''.join(seo_guide_cards_markup)}
          </div>
        </div>
      </section>"""

pages = [
    {
        "filename": "digital-seva-kendra.html",
        "canonical": "/digital-seva-kendra",
        "active_nav": "home",
        "title": "Sarathi Digital Seva Kendra | Gumasta, FSSAI, GST & PAN Bhayandar",
        "description": "Sarathi Digital Seva Kendra at Navghar Rd, Bhayander East. Assistance for Gumasta, FSSAI, Udyam MSME, GST, PAN card, passports & instant printing.",
        "keywords": "Shop Act Bhayander East, Gumasta license Mira Bhayandar, FSSAI food license Bhayander, Udyam MSME registration, GST registration Bhayander, PAN card center Chandan Park, Digital Seva Kendra Bhayander East",
        "og_title": "Sarathi Digital Seva Kendra | Bhayander East, Mira-Bhayandar",
        "og_description": f"{total_services_count} citizen, business registration, pharmacy, food, student, and print services with clear upfront pricing.",
        "body": sec_hero + sec_disclaimer + sec_popular + sec_print_strip + sec_dedicated_seo_guides + deliverables_section_html + why_sarathi_section_html + sec_reviews,
    },
    {
        "filename": "digital-seva-kendra-services.html",
        "canonical": "/digital-seva-kendra-services",
        "active_nav": "services",
        "title": f"All {total_services_count} Services & {len(seva_packages)} Bundles | Sarathi Digital Seva",
        "description": f"Browse all {total_services_count} citizen, GST, FSSAI, FDA drug licence, MahaRERA & print services plus {len(seva_packages)} startup packages in Bhayander East.",
        "keywords": f"{total_services_count} services digital seva kendra, startup business packages bhayander, GST Udyam FSSAI fees mira bhayandar, FDA drug licence documentation",
        "og_title": f"All {total_services_count} Services & Startup Packages | Sarathi Digital Seva Kendra",
        "og_description": f"Search and filter all {total_services_count} services and {len(seva_packages)} bundled startup packages with upfront assistance fees.",
        "body": render_subpage_hero(
            f"Services ({total_services_count}) & Packages",
            f"Complete {total_services_count}-Service Directory & {len(seva_packages)} Startup Packages",
            "Search by service, document, or category, filter across 9 verticals, view checklists, and send a pre-filled WhatsApp enquiry.",
            "/digital-seva-kendra-contact#request-track",
            "Request Custom Assistance",
        ) + sec_services + sec_disclaimer + sec_packages,
    },
    {
        "filename": "digital-seva-kendra-print.html",
        "canonical": "/digital-seva-kendra-print",
        "active_nav": "print",
        "title": "Fast Print, Xerox & PVC Card Desk | Sarathi Digital Seva",
        "description": "Same-day B&W print (₹3), Colour print (₹10), photocopy (₹2), scanning, A4/A3 lamination, passport photos, and PVC card printing in Bhayander East.",
        "keywords": "xerox bhayander east, colour print navghar road, pvc card printing chandan park, lamination passport photo bhayander",
        "og_title": "Fast Print, Xerox & PVC Card Desk | Sarathi Digital Seva Kendra",
        "og_description": "Send PDFs on WhatsApp or walk in at Navghar Road for crisp printing, scanning, lamination, and PVC card prints.",
        "body": render_subpage_hero(
            "Print, Xerox & PVC",
            "Fast Print, Xerox, Lamination & PVC Card Desk",
            "Send files on WhatsApp for quick printing, scanning, lamination, passport photos, and PVC card printing with same-day pickup on Navghar Road.",
            "/digital-seva-kendra-contact#request-track",
            "Send Print Enquiry",
            PRINT_WA_NUMBER,
        ) + sec_print_strip + deliverables_section_html + print_catalog_section + sec_print_how_it_works,
    },
    {
        "filename": "digital-seva-kendra-locations.html",
        "canonical": "/digital-seva-kendra-locations",
        "active_nav": "locations",
        "title": "Mira-Bhayandar Guides & Areas Served | Sarathi Digital Seva",
        "description": "Document checklists for Shop Act, FSSAI, and citizen services in Bhayander East, Bhayandar West, Mira Road, Chandan Park, Indralok & Jesal Park.",
        "keywords": "digital seva kendra chandan park, indralok jesal park document centre, mira road bhayander gumasta fssai guide",
        "og_title": "Mira-Bhayandar Local Guides & Areas We Serve | Sarathi Digital Seva Kendra",
        "og_description": "Explore local Mira-Bhayandar checklists and choose your neighbourhood to pre-fill your enquiry.",
        "body": render_subpage_hero(
            "Locations & Guides",
            "Mira-Bhayandar Local Guides & Areas We Serve",
            "Practical document preparation guides for Bhayander East, Bhayandar West, Mira Road, Chandan Park, Indralok, Jesal Park, and nearby neighbourhoods.",
            "/digital-seva-kendra-services",
            f"Browse All {total_services_count} Services",
        ) + sec_local_guides + sec_dedicated_seo_guides + sec_how_it_works + why_sarathi_section_html + sec_reviews,
    },
    {
        "filename": "digital-seva-kendra-contact.html",
        "canonical": "/digital-seva-kendra-contact",
        "active_nav": "contact",
        "title": "Enquiry, Timings & FAQ | Sarathi Digital Seva Bhayandar",
        "description": "Prepare a WhatsApp enquiry, ask about an application status, view Navghar Road (Chandan Park) timings and map, or read our 10 FAQs.",
        "keywords": "sarathi digital seva kendra contact, navghar road chandan park timings, bhayander east digital centre phone",
        "og_title": "Enquiry, Location & FAQ | Sarathi Digital Seva Kendra",
        "og_description": "Request assistance, check Navghar Road centre timings, download vCard, or read frequently asked questions.",
        "body": render_subpage_hero(
            "Enquiry, Contact & FAQ",
            "Digital Desk Enquiry, Location & FAQs",
            "Prepare a WhatsApp enquiry, ask about an existing application, view our Navghar Road address and timings, or read answers to common questions.",
            "/digital-seva-kendra-services",
            f"Explore {total_services_count} Services",
        ) + sec_request_track + sec_contact + sec_faq,
    },
]

for spec in SEO_LANDING_PAGES:
    pages.append(
        {
            "filename": f"{spec['slug']}.html",
            "canonical": f"/{spec['slug']}",
            "active_nav": "locations",
            "title": spec["title"],
            "description": spec["description"],
            "keywords": spec["keywords"],
            "og_title": spec["title"],
            "og_description": spec["description"],
            "extra_schema_json": build_seo_extra_schema(spec),
            "body": render_seo_landing_body(spec),
        }
    )

generated_html_files = []
for page in pages:
    page_html = (
        render_head(
            page["title"],
            page["description"],
            page["keywords"],
            page["canonical"],
            page["og_title"],
            page["og_description"],
            page.get("extra_schema_json", ""),
        )
        + "\n"
        + render_header(page["active_nav"])
        + page["body"]
        + shared_footer_and_scripts
    )
    Path(page["filename"]).write_text(page_html, encoding="utf-8")
    generated_html_files.append(page["filename"])

# Generated HTML is checked in; Cloudflare builds require Node only, not Python.
subprocess.run([
    "node", "node_modules/prettier/bin/prettier.cjs", "--write",
    *generated_html_files, "digital-seva-kendra.js", "styles.css", "docs/services.json"
], check=True)
if Path("operations/public").is_dir():
    for filename in (*generated_html_files, "digital-seva-kendra.js", "styles.css"):
        Path("operations/public", filename).write_bytes(Path(filename).read_bytes())
    seva_assets_dir = Path("assets/digital-seva")
    if seva_assets_dir.is_dir():
        ops_seva_assets = Path("operations/public/assets/digital-seva")
        ops_seva_assets.mkdir(parents=True, exist_ok=True)
        for asset_file in seva_assets_dir.rglob("*"):
            if asset_file.is_file():
                rel = asset_file.relative_to(seva_assets_dir)
                dest = ops_seva_assets / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(asset_file.read_bytes())
    print("✓ Synced Seva multi-page HTML, JavaScript, SVG assets and shared CSS to operations/public")
print(f"✓ Generated {', '.join(generated_html_files)}")
