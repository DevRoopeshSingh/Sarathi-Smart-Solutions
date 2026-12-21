/**
 * Sarathi Digital Seva Kendra - Frontend Architecture & Interactivity
 *
 * Implements:
 * - Live Centre Operating Hours status badge (IST calculation)
 * - Two-way synced instant Service Finder (hero + directory)
 * - Category filters and quick chips (Printing, Business, Under ₹300), and sorting
 * - Progressive disclosure / Pagination (Load More / Show All)
 * - Service Detail Modal with interactive document checklist and dynamic WhatsApp enquiry
 * - Private, in-memory WhatsApp enquiry preparation
 * - Staff-assisted status enquiries without simulated tracking
 * - Accessible focus management, keyboard navigation (Escape, Enter), and ARIA attributes
 */

import { initImagePlaceholders } from "./image-loading.mjs";

function scrollIntoViewSafe(target) {
  if (!target) return;
  const behavior = window.matchMedia("(prefers-reduced-motion: reduce)").matches
    ? "auto"
    : "smooth";
  target.scrollIntoView({ behavior, block: "start" });
}

function buildSafeWhatsAppUrl(message, number = "918369704457") {
  const MAX_URL_LENGTH = 1850;
  const base = `https://wa.me/${number}?text=`;
  let url = base + encodeURIComponent(message);
  if (url.length <= MAX_URL_LENGTH) return url;
  // Trim the text gracefully before encoding exceeds safe mobile URL bounds.
  let end = message.length;
  while (end > 80) {
    end = Math.floor(end * 0.78);
    const candidate = base + encodeURIComponent(`${message.slice(0, end).trimEnd()}…`);
    if (candidate.length <= MAX_URL_LENGTH) return candidate;
  }
  return base + encodeURIComponent(message.slice(0, 80));
}

function bootstrapDigitalSeva() {
  initImagePlaceholders();
  // 1. Parse Embedded Data
  const dataScript = document.getElementById("seva-data");
  let sevaData = { services: [], packages: [] };
  if (dataScript) {
    try {
      sevaData = JSON.parse(dataScript.textContent);
    } catch (e) {
      console.error("Could not parse embedded seva-data:", e);
    }
  }

  const ALL_SERVICES = sevaData.services || [];
  const SERVICES_BY_ID = new Map(ALL_SERVICES.map((s) => [String(s.id), s]));

  // 2. Initialize Operating Hours Status Badge
  initOperatingHoursStatus();

  // 3. Initialize Service Finder & Directory (Search, Filter, Sort, Pagination)
  const directory = initServiceFinderAndDirectory(ALL_SERVICES);

  // 4. Initialize Service Detail Modal
  const modalApi = initServiceDetailModal(SERVICES_BY_ID);
  if (directory && modalApi) {
    directory.setOpenModal(modalApi.openModal);
  }

  // 5. Initialize WhatsApp enquiry and status-question handoffs
  initServiceEnquiries(SERVICES_BY_ID);

  // 6. Initialize FAQ Accordion
  initFaqAccordion();
  initMobileNavigation();
  initActiveNavigation();
  initStatReveal();
  initWhyStagger();
  initPrintChips(SERVICES_BY_ID);
  initLocalityQuickLinks();
  initGlanceCards();
  initPackageFilters();
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", bootstrapDigitalSeva);
} else {
  bootstrapDigitalSeva();
}

/**
 * Calculates current time in Indian Standard Time (IST) and updates live open/closed indicator
 */
function initOperatingHoursStatus() {
  const badge = document.getElementById("live-centre-status");
  if (!badge) return;
  const formatter = new Intl.DateTimeFormat("en-US", {
    timeZone: "Asia/Kolkata",
    weekday: "short",
    hour: "numeric",
    minute: "numeric",
    hourCycle: "h23"
  });
  function updateStatus() {
    const parts = Object.fromEntries(
      formatter.formatToParts(new Date()).map(({ type, value }) => [type, value])
    );
    const minutes = Number(parts.hour) * 60 + Number(parts.minute);
    const open = parts.weekday !== "Sun" && minutes >= 570 && minutes < 1230;
    let message;
    if (open) message = "Open Now • Closes 8:30 PM";
    else if (parts.weekday === "Sun" || (parts.weekday === "Sat" && minutes >= 1230)) {
      message = "Closed • Opens Monday 9:30 AM • Sunday by prior appointment";
    } else if (minutes < 570) message = "Opens Today at 9:30 AM";
    else message = "Closed for Today • Opens Tomorrow 9:30 AM";
    const dot = document.createElement("span");
    dot.className = `status-dot status-dot--${open ? "open" : "closed"}`;
    dot.setAttribute("aria-hidden", "true");
    badge.replaceChildren(dot, document.createTextNode(` ${message}`));
    badge.classList.toggle("seva-badge--open", open);
    badge.classList.toggle("seva-badge--closed", !open);
  }
  updateStatus();
  setInterval(updateStatus, 60000);
}

/**
 * Manages the unified search, category tabs, filter chips, sorting, and pagination
 */
function initServiceFinderAndDirectory(allServices) {
  const heroSearchInput = document.getElementById("hero-seva-search");
  const heroSearchClear = document.getElementById("hero-search-clear");
  const heroSearchResults = document.getElementById("hero-search-results");
  const dirSearchInput = document.getElementById("seva-search");
  let openServiceModal = null;
  const dirSearchClear = document.getElementById("seva-search-clear");
  const quickPills = document.querySelectorAll(".seva-quick-pill");

  const filterTabs = document.querySelectorAll(".seva-tab");
  const quickChips = document.querySelectorAll(".seva-chip");
  const sortSelect = document.getElementById("seva-sort");
  const serviceCards = Array.from(document.querySelectorAll("#services-grid .seva-service-card"));

  const visibleCountEl = document.getElementById("filter-visible-count");
  const totalCountEl = document.getElementById("filter-total-count");
  const noResults = document.getElementById("no-services-found");
  const paginationWrap = document.getElementById("seva-pagination");
  const paginationStatusText = document.getElementById("pagination-status-text");
  const paginationProgressFill = document.getElementById("pagination-progress-fill");
  const loadMoreBtn = document.getElementById("load-more-btn");
  const showAllBtn = document.getElementById("show-all-btn");

  const searchableServices = new Map(
    allServices.map((s) => [
      String(s.id),
      `${s.name} ${s.category} ${s.documents} ${(s.keywords || []).join(" ")}`.toLowerCase()
    ])
  );
  const cardRecords = serviceCards.map((card, order) => ({
    card,
    order,
    category: card.getAttribute("data-category") || "",
    name: card.getAttribute("data-name") || "",
    charge: parseFloat(card.getAttribute("data-charge") || "0"),
    text: card.textContent.toLowerCase(),
    docs: searchableServices.get(card.dataset.id) || ""
  }));
  const PAGE_SIZE = 16;
  let currentCategory = "all";
  let currentQuery = "";
  let currentChip = "all";
  let currentSort = "default";
  let needsDefaultRestore = false;
  let visibleLimit = PAGE_SIZE;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function applyFilter(animate = false) {
    const query = currentQuery.trim().toLowerCase();

    // 1. Identify all matching cards using cached lowercase text
    const matchingCards = [];

    cardRecords.forEach((rec) => {
      const matchesCategory = currentCategory === "all" || rec.category === currentCategory;

      const matchesSearch =
        !query || rec.name.includes(query) || rec.text.includes(query) || rec.docs.includes(query);

      let matchesChip = true;
      if (currentChip === "printing") {
        matchesChip = rec.category === "printing";
      } else if (currentChip === "business") {
        matchesChip = ["business", "pharmacy", "food", "property", "ecommerce"].includes(
          rec.category
        );
      } else if (currentChip === "under300") {
        matchesChip = rec.charge > 0 && rec.charge <= 300;
      }

      if (matchesCategory && matchesSearch && matchesChip) {
        matchingCards.push(rec);
      } else {
        rec.card.classList.remove("is-entering");
        rec.card.setAttribute("hidden", "");
      }
    });

    const totalMatches = matchingCards.length;

    // 2. Sort matching cards if requested
    if (currentSort === "price-asc") {
      matchingCards.sort((a, b) => a.charge - b.charge);
      needsDefaultRestore = true;
    } else if (currentSort === "price-desc") {
      matchingCards.sort((a, b) => b.charge - a.charge);
      needsDefaultRestore = true;
    } else if (currentSort === "name-asc") {
      matchingCards.sort((a, b) => a.name.localeCompare(b.name));
      needsDefaultRestore = true;
    } else if (needsDefaultRestore) {
      matchingCards.sort((a, b) => a.order - b.order);
    }

    // 3. Batch DOM order updates when sorting changed, and avoid per-card forced reflows
    const gridContainer = document.getElementById("services-grid");
    const countToShow = Math.min(totalMatches, visibleLimit);
    const toEnter = [];

    if (gridContainer && (currentSort !== "default" || needsDefaultRestore)) {
      const frag = document.createDocumentFragment();
      matchingCards.forEach((item) => frag.appendChild(item.card));
      gridContainer.appendChild(frag);
      if (currentSort === "default") needsDefaultRestore = false;
    }

    matchingCards.forEach((item, index) => {
      if (index < countToShow) {
        const wasHidden = item.card.hasAttribute("hidden");
        item.card.removeAttribute("hidden");
        if (animate && !reducedMotion && (wasHidden || index < PAGE_SIZE)) {
          item.card.classList.remove("is-entering");
          toEnter.push(item.card);
        }
      } else {
        item.card.classList.remove("is-entering");
        item.card.setAttribute("hidden", "");
      }
    });

    if (toEnter.length > 0) {
      requestAnimationFrame(() => {
        toEnter.forEach((cardEl) => cardEl.classList.add("is-entering"));
      });
    }

    // 4. Update count displays
    if (visibleCountEl) visibleCountEl.textContent = countToShow;
    if (totalCountEl) totalCountEl.textContent = totalMatches;

    // 5. Update pagination status using GPU-composited scaleX
    if (paginationStatusText) {
      paginationStatusText.textContent = `Showing ${countToShow} of ${totalMatches} services`;
    }

    if (paginationProgressFill) {
      const pct = totalMatches > 0 ? Math.min(1, countToShow / totalMatches) : 0;
      paginationProgressFill.style.transform = `scaleX(${pct})`;
    }

    if (paginationWrap) {
      if (totalMatches <= PAGE_SIZE || countToShow >= totalMatches) {
        paginationWrap.classList.add("all-loaded");
        if (loadMoreBtn) loadMoreBtn.hidden = true;
        if (showAllBtn) showAllBtn.hidden = true;
      } else {
        paginationWrap.classList.remove("all-loaded");
        if (loadMoreBtn) {
          loadMoreBtn.hidden = false;
          const remaining = totalMatches - countToShow;
          const nextBatch = Math.min(PAGE_SIZE, remaining);
          (loadMoreBtn.querySelector("span") || loadMoreBtn).textContent =
            `Load More Services (+${nextBatch})`;
        }
        if (showAllBtn) {
          showAllBtn.hidden = false;
          (showAllBtn.querySelector("span") || showAllBtn).textContent =
            `Show All (${totalMatches})`;
        }
      }
    }

    // 6. Toggle No Results state
    if (noResults) {
      noResults.hidden = totalMatches > 0;
    }
  }

  // Load More button click
  if (loadMoreBtn) {
    loadMoreBtn.addEventListener("click", () => {
      visibleLimit += PAGE_SIZE;
      applyFilter(true);
    });
  }

  // Show All button click
  if (showAllBtn) {
    showAllBtn.addEventListener("click", () => {
      visibleLimit = 9999;
      applyFilter(true);
    });
  }

  // Category Tabs Click
  filterTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      filterTabs.forEach((t) => {
        t.classList.remove("active");
        t.setAttribute("aria-pressed", "false");
      });
      tab.classList.add("active");
      tab.setAttribute("aria-pressed", "true");

      currentCategory = tab.getAttribute("data-filter") || "all";
      visibleLimit = PAGE_SIZE; // reset pagination on category switch
      applyFilter(true);
    });
  });

  // Quick Filter Chips Click
  quickChips.forEach((chip) => {
    chip.addEventListener("click", () => {
      quickChips.forEach((c) => {
        c.classList.remove("active");
        c.setAttribute("aria-pressed", "false");
      });
      chip.classList.add("active");
      chip.setAttribute("aria-pressed", "true");

      currentChip = chip.getAttribute("data-chip") || "all";
      visibleLimit = PAGE_SIZE;
      applyFilter(true);
    });
  });

  // Sort Dropdown Change
  if (sortSelect) {
    sortSelect.addEventListener("change", (e) => {
      currentSort = e.target.value;
      applyFilter(true);
    });
  }

  function syncQuickPills(query) {
    const q = query.trim().toLowerCase();
    quickPills.forEach((pill) => {
      const pq = (pill.getAttribute("data-query") || "").trim().toLowerCase();
      const active = Boolean(q) && Boolean(pq) && (q === pq || q.includes(pq) || pq.includes(q));
      pill.classList.toggle("is-active", active);
      pill.setAttribute("aria-pressed", String(active));
    });
  }

  function appendHighlightedText(container, text, query) {
    const lower = text.toLowerCase();
    const idx = query ? lower.indexOf(query) : -1;
    if (idx === -1) {
      container.textContent = text;
      return;
    }
    if (idx > 0) container.appendChild(document.createTextNode(text.slice(0, idx)));
    const mark = document.createElement("mark");
    mark.className = "seva-search-match";
    mark.textContent = text.slice(idx, idx + query.length);
    container.appendChild(mark);
    if (idx + query.length < text.length) {
      container.appendChild(document.createTextNode(text.slice(idx + query.length)));
    }
  }

  // Two-way Synced Search Handling with Debounce
  let searchDebounce;
  function handleSearchInput(query, sourceInput) {
    currentQuery = query;
    syncQuickPills(query);

    // Synchronize both search inputs
    if (sourceInput === heroSearchInput && dirSearchInput) {
      dirSearchInput.value = query;
      if (dirSearchClear) dirSearchClear.hidden = !query;
    } else if (sourceInput === dirSearchInput && heroSearchInput) {
      heroSearchInput.value = query;
      if (heroSearchClear) heroSearchClear.hidden = !query;
    }

    clearTimeout(searchDebounce);
    if (!document.getElementById("services-grid")) return;
    searchDebounce = setTimeout(() => {
      visibleLimit = PAGE_SIZE;
      applyFilter(true);
    }, 90);
  }

  let heroActiveIndex = -1;
  function updateHeroSelection(options, nextIndex) {
    heroActiveIndex = nextIndex;
    options.forEach((opt, i) => {
      const selected = i === heroActiveIndex;
      opt.setAttribute("aria-selected", String(selected));
    });
    if (heroActiveIndex >= 0 && options[heroActiveIndex]) {
      heroSearchInput?.setAttribute("aria-activedescendant", options[heroActiveIndex].id);
      options[heroActiveIndex].scrollIntoView({ block: "nearest" });
    } else {
      heroSearchInput?.removeAttribute("aria-activedescendant");
    }
  }

  function closeHeroPreview() {
    if (!heroSearchResults || !heroSearchInput) return;
    heroSearchResults.hidden = true;
    heroSearchInput.setAttribute("aria-expanded", "false");
    heroSearchInput.removeAttribute("aria-activedescendant");
    heroActiveIndex = -1;
  }

  function renderHeroPreview(query) {
    syncQuickPills(query);
    if (!heroSearchResults || !heroSearchInput || document.getElementById("services-grid")) {
      return;
    }
    const q = query.trim().toLowerCase();
    heroActiveIndex = -1;
    heroSearchInput.removeAttribute("aria-activedescendant");
    if (!q) {
      closeHeroPreview();
      heroSearchResults.replaceChildren();
      return;
    }
    const matches = allServices.filter((s) =>
      `${s.name} ${s.category} ${s.category_name} ${s.documents} ${(s.keywords || []).join(" ")}`
        .toLowerCase()
        .includes(q)
    );
    const list = document.createElement("ul");
    list.className = "seva-hero-results-list";
    list.setAttribute("role", "presentation");

    if (matches.length === 0) {
      const empty = document.createElement("li");
      empty.className = "seva-hero-results-footer";
      empty.setAttribute("role", "status");
      empty.textContent = `No services matched "${query.trim()}". Press Enter or ask on WhatsApp.`;
      list.appendChild(empty);
      heroSearchResults.replaceChildren(list);
    } else {
      matches.slice(0, 6).forEach((svc, idx) => {
        const li = document.createElement("li");
        li.setAttribute("role", "presentation");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.id = `hero-opt-${idx}`;
        btn.className = "seva-hero-result-btn";
        btn.setAttribute("role", "option");
        btn.setAttribute("aria-selected", "false");
        const nameSpan = document.createElement("span");
        appendHighlightedText(nameSpan, svc.name, q);
        const metaSpan = document.createElement("span");
        metaSpan.className = "seva-hero-result-meta";
        metaSpan.textContent = `${svc.category_name} · ₹${svc.charge}`;
        btn.append(nameSpan, metaSpan);
        btn.addEventListener("click", () => {
          closeHeroPreview();
          if (openServiceModal) {
            openServiceModal(svc.id);
          } else {
            window.location.href = `/digital-seva-kendra-services?q=${encodeURIComponent(svc.name)}`;
          }
        });
        li.appendChild(btn);
        list.appendChild(li);
      });

      const footer = document.createElement("div");
      footer.className = "seva-hero-results-footer";
      const summary = document.createElement("span");
      summary.textContent =
        matches.length === 1 ? "1 matching service" : `${matches.length} matching services`;
      const viewAll = document.createElement("a");
      viewAll.className = "seva-hero-results-all";
      viewAll.href = `/digital-seva-kendra-services?q=${encodeURIComponent(query.trim())}`;
      viewAll.textContent = "Open in full directory →";
      footer.append(summary, viewAll);
      heroSearchResults.replaceChildren(list, footer);
    }

    heroSearchResults.hidden = false;
    heroSearchInput.setAttribute("aria-expanded", "true");
  }

  // Hero Search Input
  if (heroSearchInput) {
    const heroSearchWrap = heroSearchInput.closest(".seva-hero-search-wrap");
    heroSearchInput.addEventListener("input", (e) => {
      const val = e.target.value;
      if (heroSearchClear) heroSearchClear.hidden = !val;
      renderHeroPreview(val);
      handleSearchInput(val, heroSearchInput);
    });

    heroSearchInput.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (heroSearchResults && !heroSearchResults.hidden) {
          e.preventDefault();
          closeHeroPreview();
          return;
        }
        if (heroSearchInput.value) {
          e.preventDefault();
          heroSearchInput.value = "";
          if (heroSearchClear) heroSearchClear.hidden = true;
          renderHeroPreview("");
          handleSearchInput("", heroSearchInput);
        }
        return;
      }
      if (
        (e.key === "ArrowDown" || e.key === "ArrowUp") &&
        heroSearchResults &&
        !heroSearchResults.hidden
      ) {
        const options = [
          ...heroSearchResults.querySelectorAll('.seva-hero-result-btn[role="option"]')
        ];
        if (!options.length) return;
        e.preventDefault();
        const delta = e.key === "ArrowDown" ? 1 : -1;
        const nextIndex =
          heroActiveIndex < 0
            ? e.key === "ArrowDown"
              ? 0
              : options.length - 1
            : (heroActiveIndex + delta + options.length) % options.length;
        updateHeroSelection(options, nextIndex);
        return;
      }
      if (e.key === "Enter") {
        if (heroActiveIndex >= 0 && heroSearchResults && !heroSearchResults.hidden) {
          const activeOpt = heroSearchResults.querySelectorAll(
            '.seva-hero-result-btn[role="option"]'
          )[heroActiveIndex];
          if (activeOpt) {
            e.preventDefault();
            activeOpt.click();
            return;
          }
        }
        e.preventDefault();
        const servicesSection = document.getElementById("services");
        if (servicesSection) {
          scrollIntoViewSafe(servicesSection);
        } else {
          const val = heroSearchInput.value.trim();
          window.location.href = val
            ? `/digital-seva-kendra-services?q=${encodeURIComponent(val)}`
            : "/digital-seva-kendra-services";
        }
      }
    });

    if (heroSearchClear) {
      heroSearchClear.addEventListener("click", () => {
        heroSearchInput.value = "";
        heroSearchClear.hidden = true;
        renderHeroPreview("");
        handleSearchInput("", heroSearchInput);
        heroSearchInput.focus();
      });
    }

    if (heroSearchResults) {
      document.addEventListener("click", (e) => {
        if (
          !heroSearchResults.hidden &&
          e.target !== heroSearchInput &&
          !heroSearchResults.contains(e.target)
        ) {
          closeHeroPreview();
        }
      });
      heroSearchWrap?.addEventListener("focusout", (e) => {
        if (
          !heroSearchResults.hidden &&
          e.relatedTarget &&
          !heroSearchWrap.contains(e.relatedTarget)
        ) {
          closeHeroPreview();
        }
      });
    }
  }

  // Directory Search Input
  if (dirSearchInput) {
    dirSearchInput.addEventListener("input", (e) => {
      const val = e.target.value;
      if (dirSearchClear) dirSearchClear.hidden = !val;
      handleSearchInput(val, dirSearchInput);
    });

    if (dirSearchClear) {
      dirSearchClear.addEventListener("click", () => {
        dirSearchInput.value = "";
        dirSearchClear.hidden = true;
        handleSearchInput("", dirSearchInput);
        dirSearchInput.focus();
      });
    }
  }

  // Quick Service Shortcut Pills Click in Hero
  quickPills.forEach((pill) => {
    pill.addEventListener("click", () => {
      const q = pill.getAttribute("data-query") || "";
      const directorySection = document.getElementById("services");
      if (!directorySection) {
        window.location.href = q
          ? `/digital-seva-kendra-services?q=${encodeURIComponent(q)}`
          : "/digital-seva-kendra-services";
        return;
      }
      if (heroSearchInput) {
        heroSearchInput.value = q;
        if (heroSearchClear) heroSearchClear.hidden = !q;
      }
      if (dirSearchInput) {
        dirSearchInput.value = q;
        if (dirSearchClear) dirSearchClear.hidden = !q;
      }

      // Switch category tab to all
      filterTabs.forEach((t) => {
        const isAll = t.getAttribute("data-filter") === "all";
        t.classList.toggle("active", isAll);
        t.setAttribute("aria-pressed", isAll ? "true" : "false");
      });
      currentCategory = "all";
      currentChip = "all";
      currentSort = "default";
      if (sortSelect) sortSelect.value = "default";
      quickChips.forEach((c) => {
        const active = c.dataset.chip === "all";
        c.classList.toggle("active", active);
        c.setAttribute("aria-pressed", String(active));
      });

      currentQuery = q;
      visibleLimit = PAGE_SIZE;
      applyFilter();

      // Smooth scroll directly to the directory
      scrollIntoViewSafe(directorySection);
    });
  });

  // Apply URL query parameters (?q=, ?cat=, ?chip=) on directory page
  if (document.getElementById("services-grid")) {
    const params = new URLSearchParams(window.location.search);
    const paramQuery = (params.get("q") || "").trim();
    const paramCat = (params.get("cat") || "").trim();
    const paramChip = (params.get("chip") || "").trim();

    if (paramQuery) {
      currentQuery = paramQuery;
      syncQuickPills(paramQuery);
      if (dirSearchInput) dirSearchInput.value = paramQuery;
      if (dirSearchClear) dirSearchClear.hidden = false;
      if (heroSearchInput) heroSearchInput.value = paramQuery;
      if (heroSearchClear) heroSearchClear.hidden = false;
    }
    if (paramCat) {
      const matchingTab = [...filterTabs].find(
        (t) =>
          t.getAttribute("data-filter") === paramCat || t.getAttribute("data-category") === paramCat
      );
      if (matchingTab) {
        filterTabs.forEach((t) => {
          const active = t === matchingTab;
          t.classList.toggle("active", active);
          t.setAttribute("aria-pressed", String(active));
        });
        currentCategory = matchingTab.getAttribute("data-filter") || paramCat;
      }
    }
    if (paramChip) {
      const matchingChip = [...quickChips].find((c) => c.getAttribute("data-chip") === paramChip);
      if (matchingChip) {
        quickChips.forEach((c) => {
          const active = c === matchingChip;
          c.classList.toggle("active", active);
          c.setAttribute("aria-pressed", String(active));
        });
        currentChip = paramChip;
      }
    }
  }

  // Initial Filter Run
  applyFilter();

  return {
    setOpenModal(fn) {
      openServiceModal = fn;
    }
  };
}

/**
 * Controls the Service Detail Modal Dialog with interactive document checkboxes
 */
function initServiceDetailModal(servicesById) {
  const modal = document.getElementById("seva-detail-modal");
  if (!modal) return;

  const modalContent = modal.querySelector(".seva-modal-content");
  const closeBtn = document.getElementById("modal-close-btn");
  const modalCategoryPill = document.getElementById("modal-category-pill");
  const modalTurnaroundBadge = document.getElementById("modal-turnaround-badge");
  const modalServiceTitle = document.getElementById("modal-service-title");
  const modalPriceLabel = document.getElementById("modal-price-label");
  const modalServicePrice = document.getElementById("modal-service-price");
  const modalServicePriceType = document.getElementById("modal-service-pricetype");
  const modalFeeLabel = document.getElementById("modal-fee-label");
  const modalOfficialFee = document.getElementById("modal-official-fee");
  const modalFeeNote = document.getElementById("modal-fee-note");
  const modalMilestonesTitle = document.getElementById("modal-milestones-title");
  const modalMilestonesList = document.getElementById("modal-milestones-list");
  const modalChecklistTitle = document.getElementById("modal-checklist-title");
  const modalChecklistWrap = document.getElementById("modal-checklist-wrap");
  const checklistCounter = document.getElementById("checklist-counter");
  const modalNotesBox = document.getElementById("modal-notes-box");
  const modalNotesText = document.getElementById("modal-notes-text");
  const modalWaBtn = document.getElementById("modal-wa-btn");
  const modalBookBtn = document.getElementById("modal-book-btn");

  const DESK_WA_NUMBER = "918369704457";
  const PRINT_WA_NUMBER = "919372148452";
  const isPrintService = (service) =>
    service.category_slug === "printing" || String(service.id) === "7";

  const GOV_MILESTONES = [
    ["Initial Eligibility & Review:", "Document check and requirement validation at our desk."],
    [
      "Digital Submission:",
      "Accurate entry and portal submission with instant acknowledgment slip."
    ],
    [
      "Department Verification:",
      "Official authority review, biometric slot or inspection if applicable."
    ],
    ["Handover:", "Digital certificate, e-card or physical post tracking handover."]
  ];

  const PRINT_MILESTONES = [
    [
      "Send File / Walk In:",
      "Share your PDF or photo on WhatsApp (+91 93721 48452) or visit Shop No. 14."
    ],
    [
      "Pre-Print Check:",
      "We confirm page count, paper size, colour, lamination, or PVC card layout."
    ],
    [
      "Printing & Finishing:",
      "Crisp same-day print, photocopy, scan, or thermal lamination at our counter."
    ],
    [
      "Counter Pickup:",
      "Inspect your finished prints and collect directly at Neelkanth Stationery."
    ]
  ];

  function renderMilestones(items) {
    if (!modalMilestonesList) return;
    modalMilestonesList.replaceChildren();
    items.forEach(([title, body]) => {
      const li = document.createElement("li");
      const strong = document.createElement("strong");
      strong.textContent = title;
      li.append(strong, document.createTextNode(` ${body}`));
      modalMilestonesList.appendChild(li);
    });
  }

  let activeService = null;
  let activeChecklistItems = [];
  let lastTriggerEl = null;

  function restoreModalFocus() {
    document.body.classList.remove("seva-modal-open");
    if (lastTriggerEl && document.contains(lastTriggerEl)) {
      lastTriggerEl.focus({ preventScroll: true });
    } else if (document.getElementById("hero-seva-search")) {
      document.getElementById("hero-seva-search").focus({ preventScroll: true });
    }
    lastTriggerEl = null;
  }

  function openModal(serviceId, triggerEl = null) {
    const service = servicesById.get(String(serviceId));
    if (!service) return;

    lastTriggerEl = triggerEl || document.activeElement;
    activeService = service;
    const isPrint = isPrintService(service);

    // Populate Category & Badges
    if (modalCategoryPill) {
      modalCategoryPill.textContent = service.category_name;
      modalCategoryPill.className = `seva-category-pill seva-pill--${service.category_slug}`;
    }
    if (modalTurnaroundBadge) {
      if (isPrint) {
        modalTurnaroundBadge.textContent = "Same-day counter pickup";
      } else if (service.turnaround === "Timing confirmed after review" && service.typicalTime) {
        modalTurnaroundBadge.textContent = `Typical: ${service.typicalTime}`;
      } else {
        modalTurnaroundBadge.textContent = service.turnaround;
      }
    }
    if (modalServiceTitle) {
      modalServiceTitle.textContent = service.name;
    }
    if (modalPriceLabel) {
      modalPriceLabel.textContent = isPrint
        ? "Print / Counter Rate"
        : "Professional Assistance Fee";
    }
    if (modalServicePrice) {
      modalServicePrice.textContent = `₹${service.charge}`;
    }
    if (modalServicePriceType) {
      modalServicePriceType.textContent = `(${service.price_type || "Assistance fee"})`;
    }
    if (modalFeeLabel) {
      modalFeeLabel.textContent = isPrint ? "Print & Material Scope" : "Government / Statutory Fee";
    }
    if (modalOfficialFee) {
      modalOfficialFee.textContent = service.official_fee || "Extra at actual";
    }
    if (modalFeeNote) {
      modalFeeNote.textContent = isPrint
        ? "Confirmed before printing at counter"
        : "Official receipts provided";
    }
    if (modalMilestonesTitle) {
      modalMilestonesTitle.textContent = isPrint
        ? "Print & Pickup Workflow"
        : "Standard Application Milestones";
    }
    if (modalChecklistTitle) {
      modalChecklistTitle.textContent = isPrint
        ? "Files & Details Needed"
        : "Required Documents Checklist";
    }
    renderMilestones(isPrint ? PRINT_MILESTONES : GOV_MILESTONES);

    // Populate Document Checklist
    if (modalChecklistWrap) {
      modalChecklistWrap.replaceChildren();
      const rawDocs = service.documents || "Standard ID / Address Proof";
      // Split into clean checklist items
      activeChecklistItems = rawDocs
        .split(/[+,;]|\band\b/)
        .map((item) => item.trim())
        .filter((item) => item.length > 0);

      if (activeChecklistItems.length === 0) {
        activeChecklistItems = [rawDocs];
      }

      activeChecklistItems.forEach((docItem, idx) => {
        const itemWrap = document.createElement("label");
        itemWrap.className = "seva-checklist-item";

        const cb = document.createElement("input");
        cb.type = "checkbox";
        cb.className = "seva-doc-cb";
        cb.value = docItem;
        cb.id = `doc-cb-${idx}`;

        const span = document.createElement("span");
        span.textContent = docItem;

        cb.addEventListener("change", () => updateChecklistState(true));

        itemWrap.appendChild(cb);
        itemWrap.appendChild(span);
        modalChecklistWrap.appendChild(itemWrap);
      });

      updateChecklistState();
    }

    // Notes Box
    if (modalNotesBox && modalNotesText) {
      if (service.notes) {
        modalNotesText.textContent = service.notes;
        modalNotesBox.hidden = false;
      } else {
        modalNotesBox.hidden = true;
      }
    }

    // Modal Book Button
    if (modalBookBtn) {
      modalBookBtn.onclick = () => {
        const checkedDocs = modalChecklistWrap
          ? [...modalChecklistWrap.querySelectorAll(".seva-doc-cb:checked")]
              .map((cb) => cb.value)
              .join(", ")
          : "";
        closeModal();
        const requestSection = document.getElementById("request-track");
        const selectEl = document.getElementById("request-service-select");
        const reqTabBtn = document.getElementById("tab-btn-request");
        const nameInput = document.getElementById("request-name");
        const notesInput = document.getElementById("request-notes");

        if (reqTabBtn) reqTabBtn.click();
        if (selectEl) {
          selectEl.value = service.id;
          selectEl.dispatchEvent(new Event("change"));
        }
        if (checkedDocs && notesInput && !notesInput.value.trim()) {
          notesInput.value = `Ready: ${checkedDocs}. `;
        }
        if (requestSection && selectEl) {
          scrollIntoViewSafe(requestSection);
          setTimeout(() => {
            if (nameInput) nameInput.focus();
          }, 450);
        } else {
          const qs = new URLSearchParams({ service: service.id });
          if (checkedDocs) qs.set("docs", checkedDocs);
          window.location.href = `/digital-seva-kendra-contact?${qs.toString()}#request-track`;
        }
      };
    }

    if (modalContent) modalContent.scrollTop = 0;
    document.body.classList.add("seva-modal-open");

    // Open native dialog modal
    if (typeof modal.showModal === "function") {
      if (!modal.open) modal.showModal();
    } else {
      modal.setAttribute("open", "");
    }
    if (modalContent) {
      modalContent.scrollTop = 0;
      requestAnimationFrame(() => {
        modalContent.scrollTop = 0;
      });
    }
    if (closeBtn) {
      closeBtn.focus({ preventScroll: true });
    }
  }

  function updateChecklistState(fromUserAction = false) {
    if (!activeService) return;

    const isPrint = isPrintService(activeService);
    const checkboxes = modalChecklistWrap
      ? modalChecklistWrap.querySelectorAll(".seva-doc-cb")
      : [];
    const checked = Array.from(checkboxes).filter((cb) => cb.checked);
    const total = checkboxes.length;

    if (checklistCounter) {
      checklistCounter.textContent = isPrint
        ? `${checked.length} of ${total} files/details ready`
        : `${checked.length} of ${total} documents ready`;
      checklistCounter.classList.toggle("is-complete", total > 0 && checked.length === total);
      if (fromUserAction) {
        checklistCounter.classList.remove("is-updated");
        requestAnimationFrame(() => checklistCounter.classList.add("is-updated"));
      }
    }

    // Dynamically update WhatsApp URL
    if (modalWaBtn) {
      const waNum = isPrint ? PRINT_WA_NUMBER : DESK_WA_NUMBER;
      modalWaBtn.classList.toggle("is-progress-active", checked.length > 0);
      let waMessage = "";
      if (checked.length > 0) {
        const checkedNames = checked.map((cb) => cb.value).join(", ");
        waMessage = isPrint
          ? `Hello Sarathi Print & PVC Desk, I need counter print assistance for: ${activeService.name} (Rate: ₹${activeService.charge}). Ready: ${checked.length} of ${total} (${checkedNames}). Where should I send the files?`
          : `Hello Sarathi Digital Seva Kendra, I would like to apply for: ${activeService.name} (Estimated fee: ₹${activeService.charge}). I have ${checked.length} of ${total} documents ready: (${checkedNames}). How should I proceed?`;
      } else {
        waMessage = isPrint
          ? `Hello Sarathi Print & PVC Desk, I need counter print assistance for: ${activeService.name} (Rate: ₹${activeService.charge}). Please confirm format and pickup timing.`
          : `Hello Sarathi Digital Seva Kendra, I would like to enquire about: ${activeService.name} (Estimated fee: ₹${activeService.charge}). What is the next step and what documents are required?`;
      }

      modalWaBtn.href = buildSafeWhatsAppUrl(waMessage, waNum);
    }
  }

  function closeModal() {
    if (typeof modal.close === "function") {
      if (modal.open) modal.close();
      else restoreModalFocus();
    } else {
      modal.removeAttribute("open");
      restoreModalFocus();
    }
  }

  modal.addEventListener("close", restoreModalFocus);

  if (closeBtn) {
    closeBtn.addEventListener("click", closeModal);
  }

  // Click on dialog backdrop closes modal
  modal.addEventListener("click", (e) => {
    if (e.target === modal) {
      closeModal();
    }
  });

  // Fallback Escape & focus trapping for browsers without native dialog.showModal()
  modal.addEventListener("keydown", (e) => {
    const isFallbackOpen = typeof modal.showModal !== "function" && modal.hasAttribute("open");
    if (!modal.open && !isFallbackOpen) return;
    if (e.key === "Escape" && isFallbackOpen) {
      e.preventDefault();
      closeModal();
      return;
    }
    if (e.key === "Tab" && isFallbackOpen) {
      const focusable = [
        ...modal.querySelectorAll(
          'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
        )
      ].filter((el) => !el.hidden && el.offsetParent !== null);
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  });

  // Event Delegation for "View Checklist / Requirements" & Fast-Track buttons
  document.addEventListener("click", (e) => {
    const btn = e.target.closest(".seva-btn-details");
    if (btn) {
      const id = btn.getAttribute("data-service-id");
      if (id) {
        const serviceSelect = document.getElementById("request-service-select");
        if (serviceSelect && [...serviceSelect.options].some((opt) => opt.value === id)) {
          serviceSelect.value = id;
          serviceSelect.dispatchEvent(new Event("change"));
        }
        openModal(id, btn);
      }
    }
  });

  return { openModal };
}

/** Prepare WhatsApp enquiries without storing personal data or claiming submission. */
function initServiceEnquiries(servicesById) {
  // Remove the obsolete local-only record so shared devices do not retain old customer details.
  try {
    localStorage.removeItem("sarathi_seva_last_request");
  } catch {
    /* Storage may be disabled. */
  }

  const tabs = [...document.querySelectorAll(".seva-subtab")];
  const form = document.getElementById("seva-request-form");
  const confirmation = document.getElementById("request-confirmation");
  const error = document.getElementById("request-error");
  const serviceInput = document.getElementById("request-service-select");
  const nameInput = document.getElementById("request-name");
  const phoneInput = document.getElementById("request-phone");
  const notesInput = document.getElementById("request-notes");
  const statusForm = document.getElementById("seva-status-form");
  const trackInput = document.getElementById("track-id-input");
  const trackError = document.getElementById("track-error");
  const trackerDisplay = document.getElementById("tracker-display");
  const whatsapp = (message, number = "918369704457") => buildSafeWhatsAppUrl(message, number);

  const params = new URLSearchParams(window.location.search);
  const paramService = (params.get("service") || "").trim();
  const paramLocality = (params.get("locality") || "").trim();
  const paramDocs = (params.get("docs") || "").trim();
  const paramTab = (params.get("tab") || "").trim();
  if (
    paramService &&
    serviceInput &&
    [...serviceInput.options].some((opt) => opt.value === paramService)
  ) {
    serviceInput.value = paramService;
  }
  if (notesInput && !notesInput.value.trim()) {
    const prefillParts = [];
    if (paramLocality) prefillParts.push(`Locality: ${paramLocality}.`);
    if (paramDocs) prefillParts.push(`Ready: ${paramDocs}.`);
    if (prefillParts.length) notesInput.value = `${prefillParts.join(" ")} `;
  }

  function selectTab(tab) {
    tabs.forEach((t) => {
      const active = t === tab;
      t.classList.toggle("active", active);
      t.setAttribute("aria-selected", String(active));
      t.tabIndex = active ? 0 : -1;
      const panelId = t.getAttribute("aria-controls");
      const panelEl = panelId ? document.getElementById(panelId) : null;
      if (panelEl) panelEl.hidden = !active;
    });
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => selectTab(tab));
    tab.addEventListener("keydown", (e) => {
      let next;
      if (e.key === "ArrowRight") next = tabs[(index + 1) % tabs.length];
      if (e.key === "ArrowLeft") next = tabs[(index - 1 + tabs.length) % tabs.length];
      if (e.key === "Home") next = tabs[0];
      if (e.key === "End") next = tabs[tabs.length - 1];
      if (next) {
        e.preventDefault();
        selectTab(next);
        next.focus();
      }
    });
  });

  if (window.location.hash === "#panel-track" || paramTab === "track") {
    const trackTab = document.getElementById("tab-btn-track");
    if (trackTab) selectTab(trackTab);
  }

  function showError(node, field, message) {
    if (node) {
      node.textContent = message;
      node.hidden = false;
    }
    if (field) {
      field.setAttribute("aria-invalid", "true");
      field.focus();
    }
  }
  function clearFormErrors(targetForm, errorNode) {
    if (errorNode) errorNode.hidden = true;
    targetForm
      ?.querySelectorAll("[aria-invalid]")
      .forEach((el) => el.removeAttribute("aria-invalid"));
  }
  function editEnquiry() {
    if (confirmation) confirmation.hidden = true;
    if (form) {
      form.hidden = false;
      clearFormErrors(form, error);
    }
  }

  if (form && serviceInput && nameInput && phoneInput && notesInput) {
    const editEnquiryBtn = document.getElementById("edit-enquiry-btn");
    const newEnquiryBtn = document.getElementById("new-enquiry-btn");
    const submitBtn = form.querySelector('[type="submit"]');

    // The form remains usable when a checklist selects another service after an enquiry was prepared.
    serviceInput.addEventListener("change", editEnquiry);
    form.addEventListener("input", () => clearFormErrors(form, error));
    form.addEventListener("change", () => clearFormErrors(form, error));

    editEnquiryBtn?.addEventListener("click", () => {
      editEnquiry();
      nameInput.focus();
    });
    newEnquiryBtn?.addEventListener("click", () => {
      form.reset();
      editEnquiry();
      serviceInput.focus();
    });
    if (submitBtn) submitBtn.disabled = false;
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      clearFormErrors(form, error);
      const service = servicesById.get(serviceInput.value);
      if (!service) return showError(error, serviceInput, "Please choose a service.");
      const name = nameInput.value.trim();
      if (name.length < 2 || name.length > 100)
        return showError(error, nameInput, "Please enter your full name (2–100 characters).");
      // Accept Indian mobile numbers with optional +91/0091/0 and conventional separators only.
      const raw = phoneInput.value.trim();
      const compact = raw.replace(/[\s().-]/g, "");
      const match = /^(?:\+?91|0091|0)?([6-9]\d{9})$/.exec(compact);
      if (!match)
        return showError(
          error,
          phoneInput,
          "Enter a valid 10-digit Indian mobile number (+91 or 0 optional)."
        );
      const phone = match[1];
      const mode =
        form.querySelector('input[name="service-mode"]:checked')?.value === "online-wa"
          ? "Online assistance via WhatsApp"
          : "Walk-in at Navghar Road Centre (Chandan Park, Bhayander East)";
      const notes = notesInput.value.trim();
      if (notes.length > 1000)
        return showError(error, notesInput, "Keep notes within 1,000 characters.");
      const isPrint = service.category_slug === "printing" || String(service.id) === "7";
      const price = `₹${service.charge} (${service.price_type})`;
      const feeLine = isPrint
        ? `Print & finish note: ${service.official_fee || "Included in print rate"}`
        : `Government / statutory fee: ${service.official_fee || "Extra at actual"}`;
      const message = [
        isPrint
          ? "Hello Sarathi Print & PVC Desk, I would like assistance with:"
          : "Hello Sarathi Digital Seva Kendra, I would like assistance with:",
        `${service.name} — ${price}`,
        feeLine,
        "Other applicable charges will be confirmed by your desk.",
        `Name: ${name}`,
        `Phone: +91${phone}`,
        `Preferred mode: ${mode}`,
        ...(notes ? [`Notes: ${notes}`] : []),
        "Please confirm availability, total charges, and next steps."
      ].join("\n");
      const confirmServiceName = document.getElementById("confirm-service-name");
      const confirmCustomerName = document.getElementById("confirm-customer-name");
      const confirmServiceMode = document.getElementById("confirm-service-mode");
      const confirmServicePrice = document.getElementById("confirm-service-price");
      const confirmWaBtn = document.getElementById("confirm-wa-btn");
      if (confirmServiceName) confirmServiceName.textContent = service.name;
      if (confirmCustomerName) confirmCustomerName.textContent = name;
      if (confirmServiceMode) confirmServiceMode.textContent = mode;
      if (confirmServicePrice) confirmServicePrice.textContent = price;
      if (confirmWaBtn) {
        confirmWaBtn.href = whatsapp(message, isPrint ? "919372148452" : "918369704457");
      }
      if (confirmation) {
        form.hidden = true;
        confirmation.hidden = false;
        confirmation.focus();
      }
    });
  }

  if (statusForm && trackInput) {
    const trackSubmitBtn = statusForm.querySelector('[type="submit"]');
    if (trackSubmitBtn) trackSubmitBtn.disabled = false;
    trackInput.addEventListener("input", () => {
      if (trackerDisplay) trackerDisplay.hidden = true;
      clearFormErrors(statusForm, trackError);
    });
    statusForm.addEventListener("submit", (e) => {
      e.preventDefault();
      clearFormErrors(statusForm, trackError);
      const reference = trackInput.value.trim();
      if (
        !reference ||
        reference.length > 80 ||
        [...reference].some((char) => char.charCodeAt(0) < 32 || char.charCodeAt(0) === 127)
      ) {
        return showError(
          trackError,
          trackInput,
          "Enter the reference from your receipt or conversation (up to 80 characters)."
        );
      }
      const trackerWaHelp = document.getElementById("tracker-wa-help");
      if (trackerWaHelp) {
        trackerWaHelp.href = whatsapp(
          `Hello Sarathi Digital Seva Kendra, please check the latest status for reference: ${reference}. Please let me know if you need further details.`
        );
      }
      if (trackerDisplay) {
        trackerDisplay.hidden = false;
        trackerDisplay.focus();
      }
    });
  }
}

function initMobileNavigation() {
  const menu = document.getElementById("seva-mobile-menu");
  if (!menu) return;
  const summary = menu.querySelector("summary");
  const navLinks = [...menu.querySelectorAll("nav a")];

  const syncMenuState = () => {
    if (summary) summary.setAttribute("aria-expanded", String(menu.open));
    document.body.classList.toggle("seva-menu-open", menu.open);
    if (menu.open && navLinks[0]) {
      requestAnimationFrame(() => navLinks[0].focus());
    }
  };

  menu.addEventListener("toggle", syncMenuState);
  navLinks.forEach((link) =>
    link.addEventListener("click", () => {
      menu.open = false;
    })
  );

  const desktopQuery = window.matchMedia("(min-width: 1260px)");
  const closeOnDesktop = (mq) => {
    if (mq.matches && menu.open) menu.open = false;
  };
  desktopQuery.addEventListener("change", closeOnDesktop);

  document.addEventListener("keydown", (e) => {
    if (!menu.open) return;
    if (e.key === "Escape") {
      e.preventDefault();
      menu.open = false;
      summary?.focus();
      return;
    }
    if (e.key === "Tab" && summary && navLinks.length) {
      const focusOrder = [summary, ...navLinks];
      const first = focusOrder[0];
      const last = focusOrder[focusOrder.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  });
  document.addEventListener("click", (e) => {
    if (menu.open && (!menu.contains(e.target) || e.target === menu)) menu.open = false;
  });
}

function initActiveNavigation() {
  const navLinks = [
    ...document.querySelectorAll(".header-nav .header-link, .seva-mobile-menu nav a")
  ];
  if (!navLinks.length) return;

  const isServicesPage = /\/digital-seva-kendra-services(?:\.html)?$/i.test(
    window.location.pathname
  );
  if (!isServicesPage) return;

  const syncServicesNav = (hash = window.location.hash) => {
    const onPackages = hash === "#packages";
    navLinks.forEach((link) => {
      const href = link.getAttribute("href") || "";
      if (href === "/digital-seva-kendra-services#packages") {
        if (onPackages) link.setAttribute("aria-current", "page");
        else link.removeAttribute("aria-current");
      } else if (href === "/digital-seva-kendra-services") {
        if (onPackages) link.removeAttribute("aria-current");
        else link.setAttribute("aria-current", "page");
      }
    });
  };

  syncServicesNav();
  window.addEventListener("hashchange", () => syncServicesNav());
  navLinks.forEach((link) => {
    link.addEventListener("click", () => {
      const href = link.getAttribute("href") || "";
      if (href.startsWith("/digital-seva-kendra-services")) {
        const hashIdx = href.indexOf("#");
        syncServicesNav(hashIdx >= 0 ? href.slice(hashIdx) : "");
      }
    });
  });
}

/**
 * One-time stat count reveal when the metrics band enters the viewport
 */
function initStatReveal() {
  const grid = document.querySelector(".seva-trust-grid");
  const statEls = [...document.querySelectorAll(".seva-trust-num[data-stat-target]")];
  if (!grid || !statEls.length || grid.dataset.statRevealed === "true") return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const animateStats = () => {
    if (grid.dataset.statRevealed === "true") return;
    grid.dataset.statRevealed = "true";

    grid.querySelectorAll(".seva-trust-card").forEach((card) => {
      card.classList.add("is-stat-revealed");
    });

    const duration = 420;
    const start = performance.now();

    const step = (now) => {
      const progress = Math.min(1, (now - start) / duration);
      const eased = 1 - (1 - progress) ** 3;
      statEls.forEach((el) => {
        const target = Number(el.dataset.statTarget || "0");
        const suffix = el.dataset.statSuffix || "";
        const val = Math.round(target * eased);
        el.textContent = `${val}${suffix}`;
      });
      if (progress < 1) {
        requestAnimationFrame(step);
      }
    };

    requestAnimationFrame(step);
  };

  if (typeof IntersectionObserver !== "function") {
    animateStats();
    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        observer.disconnect();
        animateStats();
      }
    },
    { threshold: 0.25 }
  );
  observer.observe(grid);
}

/**
 * FAQ Accordion toggle indicator enhancement
 */
function initFaqAccordion() {
  const faqItems = document.querySelectorAll(".seva-faq-item");
  faqItems.forEach((item) => {
    item.addEventListener("toggle", () => {
      const toggle = item.querySelector(".seva-faq-toggle");
      if (toggle) {
        toggle.textContent = item.open ? "−" : "+";
      }
    });
  });
}

/**
 * Pre-fills the WhatsApp enquiry notes with the selected Mira-Bhayandar locality
 */
function initLocalityQuickLinks() {
  const pills = document.querySelectorAll(".seva-locality-pill");
  const notesInput = document.getElementById("request-notes");
  const requestSection = document.getElementById("request-track");
  if (!pills.length) return;

  pills.forEach((pill) => {
    pill.addEventListener("click", () => {
      const locality = pill.getAttribute("data-locality");
      if (!locality) return;
      pills.forEach((p) => {
        const active = p === pill;
        p.classList.toggle("is-active", active);
        p.setAttribute("aria-pressed", String(active));
      });
      if (!notesInput) {
        window.location.href = `/digital-seva-kendra-contact?locality=${encodeURIComponent(locality)}#request-track`;
        return;
      }
      if (notesInput) {
        const cleaned = notesInput.value.replace(/^Locality:\s*[^\n.]+\.?\s*/i, "").trim();
        notesInput.value = cleaned
          ? `Locality: ${locality}. ${cleaned}`
          : `Locality: ${locality}. `;
      }
      if (requestSection) {
        scrollIntoViewSafe(requestSection);
      }
      notesInput?.focus();
    });
  });
}

/**
 * Sequential stagger reveal for the 01–04 Why Sarathi pillars
 */
function initWhyStagger() {
  const container = document.querySelector(".seva-why-cards");
  if (!container || container.dataset.staggerRevealed === "true") return;
  const cards = [...container.querySelectorAll(".seva-why-card")];
  if (!cards.length) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  container.classList.add("has-stagger-ready");
  const reveal = () => {
    if (container.dataset.staggerRevealed === "true") return;
    container.dataset.staggerRevealed = "true";
    cards.forEach((card) => card.classList.add("is-revealed"));
  };

  if (typeof IntersectionObserver !== "function") {
    reveal();
    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        observer.disconnect();
        reveal();
      }
    },
    { threshold: 0.15 }
  );
  observer.observe(container);
}

/**
 * Interactive Print & PVC chip selection highlight and WhatsApp message tailoring
 */
function initPrintChips(servicesById) {
  const chips = [...document.querySelectorAll(".seva-print-chip")];
  const printWaBtn = document.querySelector(".seva-print-wa");
  if (!chips.length) return;

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const id = chip.getAttribute("data-service-id");
      chips.forEach((c) => {
        const active = c === chip;
        c.classList.toggle("is-selected", active);
        c.setAttribute("aria-pressed", String(active));
      });
      if (printWaBtn && id) {
        const svc = servicesById.get(String(id));
        const label = svc ? svc.name : chip.textContent.trim();
        const msg = `Hello Sarathi Print & PVC Desk, I would like to send files on WhatsApp for ${label} and pick up at Neelkanth Stationery.`;
        printWaBtn.href = buildSafeWhatsAppUrl(msg, "919372148452");
      }
    });
  });
}

/**
 * Links "Services at a Glance" cards to the 153-service directory category tabs
 */
function initGlanceCards() {
  const glanceCards = document.querySelectorAll(".seva-glance-card");
  const directorySection = document.getElementById("services");
  if (!glanceCards.length) return;

  const activeCatParam = new URLSearchParams(window.location.search).get("cat");
  const setActiveGlance = (cat) => {
    glanceCards.forEach((c) => {
      const active = Boolean(cat) && c.getAttribute("data-glance-cat") === cat;
      c.classList.toggle("is-active", active);
      c.setAttribute("aria-pressed", String(active));
    });
  };
  if (activeCatParam) setActiveGlance(activeCatParam);

  glanceCards.forEach((card) => {
    card.addEventListener("click", () => {
      const cat = card.getAttribute("data-glance-cat");
      if (!cat) return;
      setActiveGlance(cat);
      if (!directorySection) {
        window.location.href = `/digital-seva-kendra-services?cat=${encodeURIComponent(cat)}`;
        return;
      }
      const matchingTab = [...document.querySelectorAll(".seva-tab")].find(
        (tab) =>
          tab.getAttribute("data-filter") === cat || tab.getAttribute("data-category") === cat
      );
      if (matchingTab) {
        matchingTab.click();
      }
      if (directorySection) {
        scrollIntoViewSafe(directorySection);
      }
    });
  });
}

/**
 * Filters the 12 Startup & Business Packages by segment group
 */
function initPackageFilters() {
  const buttons = document.querySelectorAll(".seva-pkg-filter");
  const cards = document.querySelectorAll(".seva-package-card[data-pkg-group]");
  if (!buttons.length || !cards.length) return;

  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.getAttribute("data-pkg-filter") || "all";
      buttons.forEach((b) => {
        const active = b === btn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      cards.forEach((card) => {
        const match = target === "all" || card.getAttribute("data-pkg-group") === target;
        card.hidden = !match;
      });
    });
  });
}
