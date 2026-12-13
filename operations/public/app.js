/**
 * Sarathi Smart Solutions - Solution Planner UI Controller
 *
 * Handles accessible multi-step navigation, input validation, state preservation,
 * safe DOM rendering (zero innerHTML), clipboard copying, and WhatsApp dispatch.
 */

import { initImagePlaceholders } from "./image-loading.mjs";

import {
  buildRecommendation,
  SIZE_OPTIONS,
  CONTACT_CONFIG,
  buildWhatsAppUrl,
  SERVICE_CATALOGUE,
  describeEnquiryOptions,
  formatLeadWhatsAppMessage
} from "./recommendation.mjs";

export { CONTACT_CONFIG };

// DOM Element References
const form = document.querySelector("#solutionForm");
const steps = [...document.querySelectorAll(".form-step")];
const backButton = document.querySelector("#backButton");
const nextButton = document.querySelector("#nextButton");
const stepLabel = document.querySelector("#stepLabel");
const stepName = document.querySelector("#stepName");
const progressBar = document.querySelector("#progressBar");
const progressTrack = document.querySelector(".progress-track");
const progressWrap = document.querySelector(".progress-wrap");
const sizeGrid = document.querySelector("#sizeGrid");
const result = document.querySelector("#result");
const resultTitle = document.querySelector("#result-title");
const resultIntro = document.querySelector("#resultIntro");
const summaryText = document.querySelector("#summaryText");
const recommendationList = document.querySelector("#recommendationList");
const whatsappButton = document.querySelector("#whatsappButton");
const copyButton = document.querySelector("#copyButton");
const shareButton = document.querySelector("#shareButton");
const resetButton = document.querySelector("#resetButton");
const copyStatus = document.querySelector("#copyStatus");
const serviceGrid = document.querySelector("#serviceGrid");
const needGrid = document.querySelector("#needGrid");
const serviceOptions = document.querySelector("#serviceOptions");

const STEP_NAMES = Object.freeze(["Your space", "Your needs", "Setup size"]);
const TOTAL_STEPS = 3;

let currentStep = 1;
let currentRenderedSpace = "";

/** Create catalogue content with DOM APIs, including customer-supplied text. */
function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

function serviceIcon(pathData, className) {
  const wrapper = element("span", className);
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
  path.setAttribute("d", pathData);
  svg.append(path);
  wrapper.append(svg);
  return wrapper;
}

const SERVICE_MEDIA_MAP = {
  cctv: {
    src: "assets/images/camera-mounting-480.webp",
    alt: "Dome CCTV camera mounted above doorway with clean wiring"
  },
  network: {
    src: "assets/images/wifi-ap-installation-480.webp",
    alt: "Ceiling mounted enterprise Wi-Fi access point"
  },
  amc: {
    src: "assets/images/dvr-nvr-rack-480.webp",
    alt: "Organized 6U network server rack with NVR and patch cabling"
  },
  biometric: {
    src: "assets/images/cable-casing-finish-480.webp",
    alt: "Biometric attendance and fingerprint access control terminal with protected wiring"
  },
  intercom: {
    src: "assets/images/camera-mounting-480.webp",
    alt: "Video intercom and digital door access station installation"
  },
  locks: {
    src: "assets/images/cable-casing-finish-480.webp",
    alt: "Smart digital fingerprint and keypad door lock with neat finish"
  },
  automation: {
    src: "assets/images/wifi-ap-installation-480.webp",
    alt: "Smart home automation controller and wireless network installation"
  }
};

/** Render both public cards and selectable needs from the same catalogue. */
function renderCatalogue() {
  Object.entries(SERVICE_CATALOGUE).forEach(([id, entry], index) => {
    const card = element("article", `service-card${index === 0 ? " featured" : ""}`);
    card.dataset.service = id;
    const body = element("div");
    const categoryTag = element(
      "span",
      `service-category-tag ${entry.category === "core" ? "tag-core" : "tag-additional"}`,
      entry.category === "core" ? "Core Solution" : "Additional Service"
    );
    const link = element("a", "service-enquiry", entry.ctaLabel || "Enquire about this service →");
    link.href = "#planner";
    link.setAttribute("aria-label", `Enquire about ${entry.label}`);
    link.addEventListener("click", () => {
      revealAnchor("#planner");
      const input = needGrid?.querySelector(`input[value="${id}"]`);
      if (input) input.checked = true;
      form?.classList.remove("hidden");
      result?.classList.add("hidden");
      progressWrap?.classList.remove("hidden");
      syncServiceOptions();
      showStep(checkedValue("space") ? 2 : 1);
      // Fragment navigation runs after click handlers and can replace the focused legend.
      requestAnimationFrame(() => {
        steps[currentStep - 1]?.querySelector("legend")?.focus({ preventScroll: true });
      });
    });
    if (entry.category === "additional") {
      link.textContent = "";
      link.append(serviceIcon(entry.icon, "service-icon"), element("span", "", entry.label));
      const heading = element("h4");
      heading.append(link);
      body.append(heading);
      card.append(body);
    } else {
      const mediaInfo = SERVICE_MEDIA_MAP[id];
      if (mediaInfo) {
        const media = element("div", "service-media");
        media.setAttribute("data-image-placeholder", "");
        const img = element("img");
        img.src = mediaInfo.src;
        img.alt = mediaInfo.alt;
        img.width = 480;
        img.height = 280;
        img.loading = "lazy";
        img.decoding = "async";
        media.append(img);
        card.append(media);
      }
      body.append(
        categoryTag,
        element("h4", "", entry.label),
        element("p", "", entry.description),
        link
      );
      card.append(serviceIcon(entry.icon, "service-icon"), body);
    }
    const number = element("span", "number", String(index + 1).padStart(2, "0"));
    number.setAttribute("aria-hidden", "true");
    if (entry.category !== "additional") card.append(number);

    const coreContainer = document.querySelector("#coreServicesContainer");
    const additionalContainer = document.querySelector("#additionalServicesContainer");

    if (entry.category === "core" && coreContainer) {
      coreContainer.append(card);
    } else if (entry.category === "additional" && additionalContainer) {
      additionalContainer.append(card);
    } else {
      serviceGrid?.append(card);
    }

    const choice = element("label", "need-card");
    const input = element("input");
    input.type = "checkbox";
    input.name = "needs";
    input.value = id;
    input.setAttribute("aria-describedby", "needsHelp needsError");
    const check = element("span", "choice-check");
    check.setAttribute("aria-hidden", "true");
    const label = element("span");
    label.append(element("strong", "", entry.label), element("small", "", entry.description));
    choice.append(input, check, serviceIcon(entry.icon, "need-icon"), label);
    needGrid?.append(choice);

    const panel = element("fieldset", "service-options-panel");
    panel.dataset.service = id;
    panel.append(element("legend", "", entry.label));
    entry.fields.forEach((field) => {
      const label = element("label", "enquiry-field", field.label);
      const control = element(field.type === "select" ? "select" : "input");
      control.id = `enquiry-${id}-${field.id}`;
      control.name = `${id}.${field.id}`;
      control.dataset.field = field.id;
      control.setAttribute("aria-describedby", "enquiryHelp sizeError");
      label.htmlFor = control.id;
      if (field.type === "select") {
        const blank = element("option", "", "Not sure / discuss with me");
        blank.value = "";
        control.append(blank);
        field.options.forEach((value) => {
          const option = element("option", "", value);
          option.value = value;
          control.append(option);
        });
      } else {
        control.type = field.type;
        if (field.type === "number") {
          control.min = field.min;
          control.max = field.max;
          control.step = "1";
          control.inputMode = "numeric";
        } else {
          control.maxLength = field.maxLength;
          control.placeholder = field.placeholder;
        }
      }
      label.append(control);
      panel.append(label);
    });
    serviceOptions?.append(panel);
  });
  syncServiceOptions();
}

/** Keep answers on back/reselect, but disable and exclude deselected services. */
function syncServiceOptions() {
  const needs = checkedValues("needs");
  serviceOptions?.querySelectorAll("fieldset").forEach((panel) => {
    const selected = needs.includes(panel.dataset.service);
    panel.hidden = !selected;
    panel.disabled = !selected;
  });
}

function readEnquiryOptions() {
  return Object.fromEntries(
    checkedValues("needs").map((id) => {
      const controls =
        serviceOptions?.querySelectorAll(`[data-service="${id}"] [data-field]`) ?? [];
      return [
        id,
        Object.fromEntries([...controls].map((control) => [control.dataset.field, control.value]))
      ];
    })
  );
}

/**
 * Retrieves the checked radio value for a given field name.
 * @param {string} name
 * @returns {string}
 */
function checkedValue(name) {
  return form?.querySelector(`input[name="${name}"]:checked`)?.value ?? "";
}

/**
 * Retrieves all checked values for a checkbox group.
 * @param {string} name
 * @returns {string[]}
 */
function checkedValues(name) {
  if (!form) return [];
  return [...form.querySelectorAll(`input[name="${name}"]:checked`)].map((input) => input.value);
}

/**
 * Sets or clears the accessible error message for the current step.
 * @param {string} [message=""]
 */
function setError(message = "") {
  if (!steps[currentStep - 1]) return;
  const errorEl = steps[currentStep - 1].querySelector(".form-error");
  if (errorEl) {
    errorEl.textContent = message;
  }
}

/**
 * Dynamically builds size radio cards using safe DOM methods.
 * Preserves user's previous selection if valid for the space.
 * @param {string} space - 'Home', 'Business' or 'Society'
 */
function renderSizes(space) {
  if (!sizeGrid || !SIZE_OPTIONS[space]) return;

  const previouslySelected = checkedValue("size");
  const options = SIZE_OPTIONS[space];

  const cards = options.map((option) => {
    const label = document.createElement("label");
    label.className = "size-card";

    const input = document.createElement("input");
    input.type = "radio";
    input.name = "size";
    input.value = option.value;
    input.setAttribute("aria-describedby", "sizeHelp");
    if (option.value === previouslySelected) {
      input.checked = true;
    }

    const check = document.createElement("span");
    check.className = "choice-check";
    check.setAttribute("aria-hidden", "true");

    const strong = document.createElement("strong");
    strong.textContent = option.title;

    const small = document.createElement("small");
    small.textContent = option.description;

    label.append(input, check, strong, small);
    return label;
  });

  sizeGrid.replaceChildren(...cards);
  currentRenderedSpace = space;
}

/**
 * Updates the text and arrow of the Next button safely without innerHTML.
 * @param {boolean} isFinalStep
 */
function updateNextButton(isFinalStep) {
  if (!nextButton) return;
  const arrow = document.createElement("span");
  arrow.setAttribute("aria-hidden", "true");
  arrow.textContent = " →";

  const buttonText = isFinalStep ? "See my recommendation" : "Continue";
  nextButton.replaceChildren(document.createTextNode(buttonText), arrow);
}

/**
 * Displays the specified step, managing focus, ARIA progress, and button states.
 * @param {number} step
 */
function showStep(step, { moveFocus = true } = {}) {
  currentStep = step;

  // Toggle active class on step fieldsets
  steps.forEach((panel, index) => {
    panel.classList.toggle("active", index === step - 1);
  });

  // Update step indicators
  if (stepLabel) stepLabel.textContent = `Step ${step} of ${TOTAL_STEPS}`;
  if (stepName) stepName.textContent = STEP_NAMES[step - 1];

  // Update accessible progress bar
  const progressPercent = Math.round((step / TOTAL_STEPS) * 100);
  if (progressBar) progressBar.style.width = `${progressPercent}%`;
  if (progressTrack) {
    progressTrack.setAttribute("aria-valuenow", String(step));
    progressTrack.setAttribute(
      "aria-valuetext",
      `Step ${step} of ${TOTAL_STEPS}: ${STEP_NAMES[step - 1]}`
    );
  }

  // Toggle Back button visibility
  if (backButton) backButton.classList.toggle("hidden", step === 1);

  // Update Next button label
  updateNextButton(step === TOTAL_STEPS);

  // Clear any existing error
  setError();

  // Move screen reader focus cleanly to the step legend
  const currentLegend = steps[step - 1]?.querySelector("legend");
  if (moveFocus && currentLegend) {
    currentLegend.focus();
  }
}

/**
 * Validates whether the user has answered the current step's required question.
 * @returns {boolean}
 */
function validateCurrentStep() {
  if (currentStep === 1 && !checkedValue("space")) {
    setError("Please choose Home, Business or Housing society to continue.");
    const firstRadio = steps[0]?.querySelector('input[type="radio"]');
    firstRadio?.focus();
    return false;
  }
  if (currentStep === 2 && checkedValues("needs").length === 0) {
    setError("Please select at least one service need.");
    const firstCheckbox = steps[1]?.querySelector('input[type="checkbox"]');
    firstCheckbox?.focus();
    return false;
  }
  if (currentStep === 3 && !checkedValue("size")) {
    setError("Please choose an approximate setup size.");
    const firstSizeRadio = sizeGrid?.querySelector('input[type="radio"]');
    firstSizeRadio?.focus();
    return false;
  }
  if (currentStep === 3) {
    const invalid = serviceOptions?.querySelector("fieldset:not([disabled]) input:invalid");
    if (invalid) {
      setError(`${invalid.closest("label").firstChild.textContent}: ${invalid.validationMessage}`);
      invalid.focus();
      return false;
    }
    try {
      describeEnquiryOptions(checkedValues("needs"), readEnquiryOptions());
    } catch (error) {
      setError(error.message);
      const inputs = [
        ...(serviceOptions?.querySelectorAll('fieldset:not([disabled]) input[type="number"]') || [])
      ];
      const badInput = inputs.find(
        (input) => !/^\d+$/.test(input.value.trim()) || !input.checkValidity()
      );
      (badInput || inputs[0])?.focus();
      return false;
    }
  }
  setError();
  return true;
}

/**
 * Renders recommendation items and enquiry text using safe DOM construction.
 */
function renderResult() {
  const space = checkedValue("space");
  const needs = checkedValues("needs");
  const size = checkedValue("size");

  let recommendation;
  try {
    recommendation = buildRecommendation({
      space,
      needs,
      size,
      enquiryOptions: readEnquiryOptions()
    });
  } catch {
    setError("Unable to build recommendation. Please check your selections.");
    return;
  }

  if (resultTitle) resultTitle.textContent = recommendation.title;
  if (resultIntro) resultIntro.textContent = recommendation.intro;
  if (summaryText) summaryText.textContent = recommendation.summary;

  if (recommendationList) {
    const items = recommendation.items.map((item, index) => {
      const row = document.createElement("div");
      row.className = "recommendation-item";

      const badge = document.createElement("span");
      badge.setAttribute("aria-hidden", "true");
      badge.textContent = String(index + 1).padStart(2, "0");

      const body = document.createElement("div");
      const titleEl = document.createElement("strong");
      titleEl.textContent = item.title;

      const detailEl = document.createElement("small");
      detailEl.textContent = item.detail;

      body.append(titleEl, detailEl);
      row.append(badge, body);
      return row;
    });

    recommendationList.replaceChildren(...items);
  }

  // Populate safe WhatsApp link
  if (whatsappButton) {
    whatsappButton.href = buildWhatsAppUrl(CONTACT_CONFIG.whatsappNumber, recommendation.summary);
  }

  // Swap view from form to result
  if (form) form.classList.add("hidden");
  if (progressWrap) progressWrap.classList.add("hidden");
  if (result) {
    result.classList.remove("hidden");
    result.focus();
    result.scrollIntoView({
      behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth",
      block: "nearest"
    });
  }

  window.dispatchEvent(
    new CustomEvent("sarathi:event", {
      detail: { event: "planner_completion", space, size, needs }
    })
  );
}

// Event Listeners
nextButton?.addEventListener("click", () => {
  if (!validateCurrentStep()) return;

  const selectedSpace = checkedValue("space");
  if (currentStep === 1) {
    // Only re-render sizes if space changed or not yet rendered
    if (currentRenderedSpace !== selectedSpace) {
      renderSizes(selectedSpace);
    }
  }

  if (currentStep < TOTAL_STEPS) {
    showStep(currentStep + 1);
  } else {
    renderResult();
  }
});

backButton?.addEventListener("click", () => {
  if (currentStep > 1) {
    showStep(currentStep - 1);
  }
});

// Clear error automatically whenever any form input changes
form?.addEventListener("change", (event) => {
  setError();
  if (event.target.name === "needs") syncServiceOptions();
  // If user changed space while on Step 1, keep sizeGrid synced
  if (currentStep === 1) {
    const newSpace = checkedValue("space");
    if (newSpace && newSpace !== currentRenderedSpace) {
      renderSizes(newSpace);
    }
  }
});

// Copy enquiry summary to clipboard
copyButton?.addEventListener("click", async () => {
  const summary = summaryText?.textContent ?? "";
  if (!summary) return;

  window.dispatchEvent(
    new CustomEvent("sarathi:event", {
      detail: { event: "planner_whatsapp_share", method: "clipboard_copy" }
    })
  );

  try {
    await navigator.clipboard.writeText(summary);
    if (copyStatus) {
      copyStatus.textContent =
        "Enquiry summary copied! You can paste it into WhatsApp, SMS, or email.";
    }
  } catch {
    if (copyStatus) {
      copyStatus.textContent = "Please select the enquiry summary text above and copy it manually.";
    }
  }
});

// Web Share API with clipboard fallback
shareButton?.addEventListener("click", async () => {
  const summary = summaryText?.textContent ?? "";
  if (!summary) return;

  window.dispatchEvent(
    new CustomEvent("sarathi:event", {
      detail: { event: "planner_whatsapp_share", method: "web_share" }
    })
  );

  if (typeof navigator.share === "function") {
    try {
      await navigator.share({
        title: "Sarathi Smart Solutions Enquiry",
        text: summary
      });
      if (copyStatus) {
        copyStatus.textContent = "Share sheet opened — choose your preferred app to send.";
      }
    } catch (error) {
      if (error && error.name !== "AbortError" && copyStatus) {
        copyStatus.textContent = "Unable to open share sheet. Please use 'Copy enquiry summary'.";
      }
    }
  } else {
    try {
      await navigator.clipboard.writeText(summary);
      if (copyStatus) {
        copyStatus.textContent =
          "Sharing is not supported on this browser; summary copied to clipboard instead.";
      }
    } catch {
      if (copyStatus) {
        copyStatus.textContent =
          "Please select the enquiry summary text above and copy it manually.";
      }
    }
  }
});

whatsappButton?.addEventListener("click", () => {
  window.dispatchEvent(
    new CustomEvent("sarathi:event", {
      detail: { event: "planner_whatsapp_share", method: "whatsapp_link" }
    })
  );
});

// Reset planner to initial state
resetButton?.addEventListener("click", () => {
  if (form) form.reset();
  syncServiceOptions();
  currentRenderedSpace = "";
  if (sizeGrid) sizeGrid.replaceChildren();
  if (result) result.classList.add("hidden");
  if (form) form.classList.remove("hidden");
  if (progressWrap) progressWrap.classList.remove("hidden");
  if (copyStatus) copyStatus.textContent = "";
  showStep(1);
});

// Accessible FAQ Accordion Handler
function initFaqAccordion() {
  const faqList = document.querySelector("#faqList");
  if (!faqList) return;

  const triggers = [...faqList.querySelectorAll(".faq-trigger")];

  triggers.forEach((trigger, index) => {
    trigger.addEventListener("click", () => {
      const card = trigger.closest(".faq-card");
      const isExpanded = trigger.getAttribute("aria-expanded") === "true";
      const targetId = trigger.getAttribute("aria-controls");
      const panel = targetId
        ? document.getElementById(targetId)
        : card?.querySelector(".faq-content");

      const willExpand = !isExpanded;
      trigger.setAttribute("aria-expanded", String(willExpand));

      if (panel) {
        panel.hidden = !willExpand;
      }

      if (card) {
        card.classList.toggle("is-open", willExpand);
        if (willExpand) {
          card.setAttribute("open", "");
        } else {
          card.removeAttribute("open");
        }
      }
    });

    trigger.addEventListener("keydown", (e) => {
      let targetIndex = null;
      if (e.key === "ArrowDown") {
        targetIndex = (index + 1) % triggers.length;
      } else if (e.key === "ArrowUp") {
        targetIndex = (index - 1 + triggers.length) % triggers.length;
      } else if (e.key === "Home") {
        targetIndex = 0;
      } else if (e.key === "End") {
        targetIndex = triggers.length - 1;
      }

      if (targetIndex !== null) {
        e.preventDefault();
        triggers[targetIndex]?.focus();
      }
    });
  });
}

// Keep duplicate protection in memory only; never persist customer details.
const recentLeadSubmissions = new Map();

function getLeadEndpoint(formEl) {
  const inline = formEl.dataset.leadEndpoint?.trim();
  if (inline && !inline.startsWith("__")) return inline;
  const meta = document.querySelector('meta[name="sarathi-lead-endpoint"]')?.content?.trim();
  if (meta && !meta.startsWith("__")) return meta;
  return "";
}

function createHandoffControls(waUrl, waMessage) {
  const waLink = element("a", "button whatsapp-btn", "");
  waLink.href = waUrl;
  waLink.target = "_blank";
  waLink.rel = "noopener noreferrer";
  const svgNS = "http://www.w3.org/2000/svg";
  const waSvg = document.createElementNS(svgNS, "svg");
  waSvg.setAttribute("viewBox", "0 0 24 24");
  waSvg.setAttribute("aria-hidden", "true");
  const waPath = document.createElementNS(svgNS, "path");
  waPath.setAttribute(
    "d",
    "M12.031 2c-5.516 0-9.969 4.453-9.969 9.969 0 1.766.469 3.484 1.344 5l-1.406 5.156 5.281-1.375c1.469.797 3.109 1.219 4.75 1.219 5.516 0 9.969-4.453 9.969-9.969S17.547 2 12.031 2zm5.813 14.125c-.25.703-1.438 1.344-2 1.422-.516.078-1.156.109-1.875-.125-.438-.141-.984-.328-1.688-.641-2.969-1.281-4.906-4.281-5.047-4.469-.141-.188-1.203-1.609-1.203-3.063s.766-2.172 1.031-2.469c.266-.297.578-.375.781-.375.188 0 .391 0 .563.016.188.016.438-.078.688.516.25.609.859 2.094.938 2.25.078.156.125.328.016.531-.094.203-.156.328-.313.5-.156.172-.313.391-.453.516-.156.156-.313.328-.141.641.172.313.781 1.281 1.672 2.078 1.156 1.031 2.125 1.344 2.438 1.5.313.156.484.125.672-.078.188-.203.781-.906.984-1.219.203-.313.406-.266.688-.156.281.109 1.797.844 2.109 1s.516.234.594.359c.078.125.078.734-.172 1.438z"
  );
  waSvg.append(waPath);
  waLink.append(waSvg, document.createTextNode("Open prepared enquiry in WhatsApp"));

  const copyBtn = element("button", "button ghost lead-copy-btn", "Copy enquiry details");
  copyBtn.type = "button";
  copyBtn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(waMessage);
      copyBtn.textContent = "Copied! Paste in WhatsApp or SMS";
    } catch {
      copyBtn.textContent = "Please call +91 83697 04457";
    }
  });

  const actions = element("div", "lead-handoff-actions");
  actions.append(waLink, copyBtn);
  return actions;
}

function initLeadForms() {
  // Remove records saved by older versions of this website on this device.
  try {
    localStorage.removeItem("sarathi_leads");
  } catch {
    // Forms also work when browser storage is unavailable.
  }

  let leadFormSeq = 0;
  document.querySelectorAll(".lead-form").forEach((formEl) => {
    const formIdx = leadFormSeq++;
    const formSource = formEl.dataset.formSource || "website-survey";
    const feedback = formEl.querySelector(".lead-feedback");
    const handoff = formEl.querySelector(".lead-handoff");
    const submitBtn = formEl.querySelector(".lead-submit-btn");
    if (!submitBtn || !feedback || !handoff) return;
    submitBtn.disabled = false;
    const controls = [...formEl.querySelectorAll("[required]")];
    const errors = new Map();
    controls.forEach((control, index) => {
      const error = element("span", "lead-field-error");
      error.id = `${formSource}-${formIdx}-error-${index}`;
      error.hidden = true;
      const describedBy = control.getAttribute("aria-describedby");
      control.setAttribute("aria-describedby", [describedBy, error.id].filter(Boolean).join(" "));
      (control.closest("label") || control.parentElement)?.append(error);
      errors.set(control, error);
    });

    formEl.addEventListener(
      "focusin",
      () => {
        window.dispatchEvent(
          new CustomEvent("sarathi:event", {
            detail: { event: "form_start", formSource }
          })
        );
      },
      { once: true }
    );

    const handleFieldEdit = (event) => {
      const error = errors.get(event.target);
      if (error) {
        error.hidden = true;
        error.textContent = "";
        event.target.removeAttribute("aria-invalid");
      }
      // Do not leave a stale message link after details are edited.
      handoff.replaceChildren();
      handoff.hidden = true;
      feedback.textContent = "";
      feedback.className = "lead-feedback";
    };
    formEl.addEventListener("input", handleFieldEdit);
    formEl.addEventListener("change", handleFieldEdit);

    formEl.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (formEl.dataset.submitting === "true" || formEl.elements.botcheck?.value) return;

      const fields = formEl.elements;
      const name = fields.leadName.value.trim();
      const phone = fields.leadPhone.value.trim();
      const compactPhone = phone.replace(/[\s().-]/g, "");
      const phoneMatch = /^(?:\+?91|0091|0)?([6-9]\d{9})$/.exec(compactPhone);
      const standardPhone = phoneMatch ? phoneMatch[1] : "";
      let firstInvalid;
      controls.forEach((control) => {
        let message = "";
        if (control.name === "leadName" && (name.length < 2 || name.length > 80)) {
          message = "Enter your name using 2–80 characters.";
        } else if (control.name === "leadPhone" && !phoneMatch) {
          message =
            "Enter a valid 10-digit Indian mobile number starting with 6–9 (+91 or 0 optional).";
        } else if (control.name === "leadConsent" && !control.checked) {
          message = "Please agree to be contacted about this enquiry.";
        } else if (control.tagName === "SELECT" && !control.value) {
          message =
            control.name === "leadSpace"
              ? "Choose your property type."
              : "Choose your locality or service.";
        }
        const error = errors.get(control);
        error.textContent = message;
        error.hidden = !message;
        control.setAttribute("aria-invalid", String(Boolean(message)));
        if (message && !firstInvalid) firstInvalid = control;
      });
      if (firstInvalid) {
        feedback.textContent = "Please correct the highlighted fields before submitting.";
        feedback.className = "lead-feedback error";
        firstInvalid.focus();
        window.dispatchEvent(
          new CustomEvent("sarathi:event", {
            detail: { event: "form_submission_failure", formSource, reason: "validation_failed" }
          })
        );
        return;
      }

      const locality = fields.leadLocality.value;
      const propertyType = fields.leadSpace.value;
      const service = fields.leadService.value;
      const requirement = fields.leadRequirement?.value.trim().slice(0, 600) || "";
      const waMessage = formatLeadWhatsAppMessage({
        name,
        phone: standardPhone,
        locality,
        propertyType,
        service,
        message: requirement,
        formSource
      });
      const waUrl = buildWhatsAppUrl(CONTACT_CONFIG.whatsappNumber, waMessage);
      const handoffControls = createHandoffControls(waUrl, waMessage);
      handoff.replaceChildren(
        element(
          "p",
          "",
          "You can also send your prepared enquiry directly on WhatsApp or copy it below."
        ),
        handoffControls
      );
      handoff.hidden = false;

      const now = Date.now();
      for (const [key, time] of recentLeadSubmissions) {
        if (now - time >= 60000) recentLeadSubmissions.delete(key);
      }
      // Identical enquiries across both forms do not launch multiple windows.
      const fingerprint = JSON.stringify([
        name,
        standardPhone,
        locality,
        propertyType,
        service,
        requirement
      ]);
      if (recentLeadSubmissions.has(fingerprint)) {
        feedback.textContent =
          "This enquiry is already prepared. Use the WhatsApp link below to continue; your survey is confirmed only after we reply.";
        feedback.className = "lead-feedback success";
        return;
      }

      formEl.dataset.submitting = "true";
      formEl.setAttribute("aria-busy", "true");
      const buttonContent = [...submitBtn.childNodes].map((node) => node.cloneNode(true));
      submitBtn.disabled = true;

      const endpoint = getLeadEndpoint(formEl);
      if (endpoint) {
        submitBtn.textContent = "Sending enquiry…";
        feedback.textContent = "Submitting your survey enquiry…";
        feedback.className = "lead-feedback loading";
        try {
          const response = await fetch(endpoint, {
            method: "POST",
            signal:
              typeof AbortSignal !== "undefined" && typeof AbortSignal.timeout === "function"
                ? AbortSignal.timeout(10000)
                : undefined,
            headers: {
              "Content-Type": "application/json",
              Accept: "application/json"
            },
            body: JSON.stringify({
              name,
              phone: standardPhone,
              locality,
              propertyType,
              service,
              message: requirement,
              formSource,
              pageUrl: window.location.href
            })
          });
          if (!response.ok) throw new Error(`HTTP ${response.status}`);
          recentLeadSubmissions.set(fingerprint, Date.now());
          feedback.textContent =
            "Enquiry received! Our Mira-Bhayandar team will contact you to confirm your site survey timing.";
          feedback.className = "lead-feedback success";
          window.dispatchEvent(
            new CustomEvent("sarathi:event", {
              detail: { event: "lead_form_submitted", formSource, service, delivery: "api" }
            })
          );
        } catch {
          feedback.textContent =
            "Direct submission is temporarily unavailable. Please tap WhatsApp below or call +91 83697 04457 so we do not miss your enquiry.";
          feedback.className = "lead-feedback error";
          window.dispatchEvent(
            new CustomEvent("sarathi:event", {
              detail: { event: "form_submission_failure", formSource, reason: "api_error" }
            })
          );
        } finally {
          submitBtn.disabled = false;
          submitBtn.replaceChildren(...buttonContent);
          formEl.removeAttribute("aria-busy");
          formEl.dataset.submitting = "false";
        }
        return;
      }

      recentLeadSubmissions.set(fingerprint, now);
      submitBtn.textContent = "Opening WhatsApp…";
      feedback.textContent = "Preparing your WhatsApp enquiry…";
      feedback.className = "lead-feedback loading";
      try {
        // Synchronous launch preserves browser user activation when no backend endpoint is configured.
        window.open(waUrl, "_blank", "noopener,noreferrer");
      } catch {
        // The accessible handoff link remains available for blocked popups.
      }
      feedback.textContent =
        "Your enquiry is ready. Send it in WhatsApp to reach us. Your site survey is not booked until we confirm availability and timing.";
      feedback.className = "lead-feedback success";
      window.dispatchEvent(
        new CustomEvent("sarathi:event", {
          detail: { event: "lead_whatsapp_prepared", formSource, service }
        })
      );
      setTimeout(() => {
        submitBtn.disabled = false;
        submitBtn.replaceChildren(...buttonContent);
        formEl.removeAttribute("aria-busy");
        formEl.dataset.submitting = "false";
      }, 600);
    });
  });
}

// Conversion tracking & analytics hooks
function initAnalytics() {
  document.querySelectorAll('a[href^="tel:"]').forEach((link) => {
    link.addEventListener("click", () => {
      window.dispatchEvent(
        new CustomEvent("sarathi:event", {
          detail: { event: "phone_cta_click", call_click: true, href: link.href }
        })
      );
    });
  });

  document.addEventListener("click", (event) => {
    if (event.target?.closest?.('a[href*="wa.me"]')) {
      window.dispatchEvent(
        new CustomEvent("sarathi:event", {
          detail: { event: "whatsapp_cta_click", whatsapp_click: true }
        })
      );
    }
  });

  document
    .querySelectorAll('a[href*="#planner"], a[href*="#survey"], .hero-cta-primary, .nav-cta')
    .forEach((link) => {
      link.addEventListener("click", () => {
        window.dispatchEvent(
          new CustomEvent("sarathi:event", {
            detail: {
              event: "free_survey_cta_click",
              href: link.getAttribute("href"),
              text: link.textContent.trim()
            }
          })
        );
      });
    });

  document.querySelectorAll(".package-cta, .package-card a").forEach((link) => {
    link.addEventListener("click", () => {
      const card = link.closest(".package-card");
      const title = card?.querySelector("h3")?.textContent.trim() || "";
      const price = card?.querySelector(".price-val")?.textContent.trim() || "";
      window.dispatchEvent(
        new CustomEvent("sarathi:event", {
          detail: { event: "package_cta_click", package: title, price, href: link.href }
        })
      );
    });
  });

  document.querySelectorAll('a[href*="g.page"], a[href*="review"]').forEach((link) => {
    link.addEventListener("click", () => {
      window.dispatchEvent(
        new CustomEvent("sarathi:event", {
          detail: { event: "google_review_link_click", href: link.href }
        })
      );
    });
  });

  document.querySelectorAll('a[href*="google.com/maps"]').forEach((link) => {
    link.addEventListener("click", () => {
      window.dispatchEvent(
        new CustomEvent("sarathi:event", {
          detail: { event: "location_map_click", href: link.href }
        })
      );
    });
  });

  const ga4Id = document.querySelector('meta[name="sarathi-ga4-id"]')?.content?.trim() || "";
  if (ga4Id && /^G-[A-Z0-9]+$/i.test(ga4Id)) {
    window.dataLayer = window.dataLayer || [];
    window.gtag =
      window.gtag ||
      function gtag() {
        window.dataLayer.push(arguments);
      };
    window.gtag("js", new Date());
    window.gtag("config", ga4Id, { anonymize_ip: true });
    const script = document.createElement("script");
    script.async = true;
    script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(ga4Id)}`;
    document.head.append(script);
  }

  window.addEventListener("sarathi:event", (event) => {
    const detail = event.detail || {};
    if (!detail.event) return;
    const safePayload = {
      page_path: window.location.pathname,
      ...(detail.formSource ? { form_source: detail.formSource } : {}),
      ...(detail.service ? { service: detail.service } : {}),
      ...(detail.package ? { package: detail.package } : {}),
      ...(detail.price ? { price: detail.price } : {}),
      ...(detail.reason ? { reason: detail.reason } : {}),
      ...(detail.delivery ? { delivery: detail.delivery } : {})
    };
    if (typeof window.gtag === "function") {
      window.gtag("event", detail.event, safePayload);
    }
  });
}

// Native optional sections remain usable without JavaScript; anchor links reveal their content.
function revealAnchor(hash) {
  const target = hash.startsWith("#") ? document.getElementById(hash.slice(1)) : null;
  if (!target) return;
  if (target instanceof HTMLDetailsElement) target.open = true;
  for (let parent = target.parentElement; parent; parent = parent.parentElement) {
    if (parent instanceof HTMLDetailsElement) parent.open = true;
  }
}

function initNavigation() {
  const toggle = document.querySelector(".menu-toggle");
  const nav = document.querySelector("#main-navigation");
  if (toggle && nav) {
    toggle.hidden = false;
    nav.dataset.menuReady = "true";
    const closeMenu = ({ restoreFocus = false } = {}) => {
      nav.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
      if (restoreFocus) toggle.focus();
    };
    toggle.addEventListener("click", () => {
      const isOpen = toggle.getAttribute("aria-expanded") !== "true";
      toggle.setAttribute("aria-expanded", String(isOpen));
      nav.classList.toggle("is-open", isOpen);
    });
    const syncActiveHashLink = (hash = window.location.hash) => {
      nav.querySelectorAll(".header-link").forEach((link) => {
        const href = link.getAttribute("href") || "";
        const active = Boolean(hash) && href === hash;
        link.classList.toggle("is-active", active);
        if (active) link.setAttribute("aria-current", "location");
        else if (link.getAttribute("aria-current") === "location") {
          link.removeAttribute("aria-current");
        }
      });
    };
    syncActiveHashLink();
    window.addEventListener("hashchange", () => {
      syncActiveHashLink();
      revealAnchor(window.location.hash);
    });
    nav.addEventListener("click", (event) => {
      const link = event.target.closest("a");
      if (!link) return;
      closeMenu();
      const hash = link.getAttribute("href");
      if (hash?.startsWith("#")) {
        syncActiveHashLink(hash);
        revealAnchor(hash);
        const target = document.getElementById(hash.slice(1));
        const focusTarget =
          target instanceof HTMLDetailsElement ? target.querySelector("summary") : target;
        if (focusTarget) {
          if (!focusTarget.hasAttribute("tabindex") && focusTarget.tagName !== "SUMMARY") {
            focusTarget.setAttribute("tabindex", "-1");
          }
          requestAnimationFrame(() => focusTarget.focus({ preventScroll: true }));
        }
      }
    });
    document.addEventListener("click", (event) => {
      if (
        toggle.getAttribute("aria-expanded") === "true" &&
        !nav.contains(event.target) &&
        !toggle.contains(event.target)
      ) {
        closeMenu();
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        closeMenu({ restoreFocus: true });
      }
    });
    window.matchMedia("(max-width: 920px)").addEventListener("change", () => closeMenu());
  } else {
    window.addEventListener("hashchange", () => revealAnchor(window.location.hash));
  }
  document.querySelectorAll('a[href^="#"]').forEach((link) => {
    link.addEventListener("click", () => revealAnchor(link.getAttribute("href")));
  });
  revealAnchor(window.location.hash);
}

function initSurveillanceMonitor() {
  const monitor = document.querySelector("#surveillanceMonitor");
  if (!monitor) return;

  const clock = monitor.querySelector("#hudClock");
  const channelDisplay = monitor.querySelector("#hudChannel");
  const feedImg = monitor.querySelector("#monitorFeedImg");
  const channelBtns = monitor.querySelectorAll(".channel-btn");
  const irBtn = monitor.querySelector("#irModeBtn");
  const screen = monitor.querySelector("#monitorScreen");

  function updateClock() {
    if (!clock) return;
    const now = new Date();
    const pad = (n) => String(n).padStart(2, "0");
    clock.textContent = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())} ${pad(now.getHours())}:${pad(now.getMinutes())}:${pad(now.getSeconds())}`;
  }
  updateClock();
  setInterval(updateClock, 1000);

  channelBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      channelBtns.forEach((b) => {
        b.classList.remove("is-active");
        b.setAttribute("aria-selected", "false");
      });
      btn.classList.add("is-active");
      btn.setAttribute("aria-selected", "true");

      const newSrc = btn.dataset.feedSrc;
      const newCh = btn.dataset.feedCh;
      const newDesc = btn.dataset.feedDesc;

      if (feedImg && newSrc) {
        feedImg.src = newSrc;
        feedImg.alt = newDesc || "Surveillance camera feed simulation";
      }
      if (channelDisplay && newCh) {
        channelDisplay.textContent = newCh;
      }
    });
  });

  if (irBtn && screen) {
    irBtn.addEventListener("click", () => {
      const isNight = screen.classList.toggle("night-vision-active");
      irBtn.setAttribute("aria-pressed", isNight ? "true" : "false");
      irBtn.classList.toggle("is-active", isNight);
    });
  }
}

/**
 * Initialises interactive category filter controls for the installation portfolio gallery.
 */
function initGalleryFilters() {
  const filterNav = document.querySelector(".gallery-filter-nav");
  if (!filterNav) return;

  const filterBtns = filterNav.querySelectorAll(".gallery-filter-btn");
  const proofCards = document.querySelectorAll("#work-gallery .proof-card");

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      filterBtns.forEach((b) => {
        b.classList.remove("is-active");
        b.setAttribute("aria-selected", "false");
      });
      btn.classList.add("is-active");
      btn.setAttribute("aria-selected", "true");

      const filter = btn.dataset.filter;
      proofCards.forEach((card) => {
        const category = card.dataset.galleryCategory;
        if (filter === "all" || category === filter) {
          card.classList.remove("is-hidden");
        } else {
          card.classList.add("is-hidden");
        }
      });
    });
  });
}

// Initialise page
initImagePlaceholders();
initNavigation();
if (document.getElementById("solutionForm")) {
  renderCatalogue();
  showStep(1, { moveFocus: false });
}
initFaqAccordion();
initLeadForms();
initAnalytics();
initSurveillanceMonitor();
initGalleryFilters();
