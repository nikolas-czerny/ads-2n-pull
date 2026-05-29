const REGIONS = {
  EU: ["ES", "PT", "IT", "BE", "NL", "LU", "AT", "DE", "FI", "SE", "DK", "FR", "IE", "PL"],
  DACH: ["DE", "AT", "CH"],
  Nordics: ["FI", "SE", "NO", "DK"],
  US_UK: ["US", "GB", "CA", "AU"],
  CEE: ["CZ", "SK", "PL", "AT"]
};

const PLATFORM_CONFIG = {
  meta: {
    label: "Meta",
    endpoint: "/meta/get_data",
    heroTitle: "Pull Meta ads without touching raw APIs.",
    heroCopy: "Use Meta-specific page names, reached countries and Meta fields, then export the result.",
    itemName: "Meta advertisers",
    competitorCardTitle: "Meta advertisers",
    competitorCardSubtitle: "Comma-separated Meta page / advertiser names.",
    competitorLabel: "Meta page names / advertiser search terms",
    competitorHint: "Use page / advertiser names as your Meta endpoint expects them.",
    competitorPlaceholder: "Aiphone, Akuvox, Hikvision, Dahua, Salto Systems",
    countryCardTitle: "Meta countries",
    countryCardSubtitle: "Countries where the ad reached people.",
    countryLabel: "Ad reached countries",
    countryHint: "Meta uses ad_reached_countries, e.g. CZ, DE, US.",
    countryPlaceholder: "CZ, DE, US, GB, FR",
    dateFromLabel: "Delivery start",
    dateToLabel: "Delivery end",
    statusLabel: "Ad active status",
    dateOptionsSubtitle: "Meta date filter should match ad delivery overlap.",
    defaultStatus: "ALL",
    statusOptions: [
      { value: "ACTIVE", text: "Active only" },
      { value: "INACTIVE", text: "Inactive only" },
      { value: "ALL", text: "All active + inactive" }
    ],
    fieldsTitle: "Meta fields to pull",
    fieldsSubtitle: "These are sent to the backend as selected Meta field groups.",
    fields: [
      { key: "id", title: "Ad ID", apiKey: "id", desc: "Unique identifier for the ad", type: "required", checked: true },
      { key: "page_name", title: "Page name", apiKey: "page_name", desc: "Advertiser / brand name", type: "required", checked: true },
      { key: "page_id", title: "Page ID", apiKey: "page_id", desc: "Numeric Meta page ID", type: "optional", checked: true },
      { key: "ad_creative_bodies", title: "Ad copy text", apiKey: "ad_creative_bodies", desc: "All text body variants of the ad", type: "optional", checked: true },
      { key: "ad_creative_link_titles", title: "Link headline", apiKey: "ad_creative_link_titles", desc: "Headline text on link ads", type: "optional", checked: true },
      { key: "ad_creative_link_captions", title: "Link captions", apiKey: "ad_creative_link_captions", desc: "Caption / CTA label text", type: "optional", checked: true },
      { key: "ad_snapshot_url", title: "Creative snapshot URL", apiKey: "ad_snapshot_url", desc: "URL to view / download the ad visual", type: "optional", checked: true },
      { key: "ad_delivery_start_time", title: "Delivery start date", apiKey: "ad_delivery_start_time", desc: "When the ad started running", type: "optional", checked: true },
      { key: "ad_delivery_stop_time", title: "Delivery end date", apiKey: "ad_delivery_stop_time", desc: "When ad stopped; blank if still active", type: "optional", checked: true },
      { key: "impressions", title: "Impressions range", apiKey: "impressions", desc: "Estimated low/high impression count", type: "optional", checked: true },
      { key: "spend", title: "Spend range", apiKey: "spend", desc: "Estimated low/high spend amount", type: "optional", checked: true },
      { key: "currency", title: "Currency", apiKey: "currency", desc: "Currency of the spend estimate", type: "optional", checked: true },
      { key: "publisher_platforms", title: "Publisher platforms", apiKey: "publisher_platforms", desc: "Facebook / Instagram / Messenger / Audience Network", type: "optional", checked: false },
      { key: "demographic_distribution", title: "Demographic distribution", apiKey: "demographic_distribution", desc: "Age & gender breakdown of viewers when available", type: "optional", checked: false },
      { key: "region_distribution", title: "Region distribution", apiKey: "region_distribution", desc: "Sub-country geographic breakdown when available", type: "optional", checked: false },
      { key: "languages", title: "Languages", apiKey: "languages", desc: "Detected language(s) of the ad", type: "optional", checked: false },
      { key: "bylines", title: "Bylines", apiKey: "bylines", desc: "Paid for by label shown on the ad", type: "optional", checked: false }
    ],
    payloadAliases: (payload) => ({
      meta_page_names: payload.competitors,
      ad_reached_countries: payload.countries,
      ad_active_status: payload.ad_status
    })
  },

  google: {
    label: "Google",
    endpoint: "/google-pull/pull",
    heroTitle: "Pull Google Ads Transparency data.",
    heroCopy: "Use Google advertiser names, region codes and Google-specific output groups like surfaces and creative URLs.",
    itemName: "Google advertiser terms",
    competitorCardTitle: "Google advertiser search",
    competitorCardSubtitle: "Search advertiser_disclosed_name and advertiser_legal_name.",
    competitorLabel: "Advertiser disclosed/legal name search",
    competitorHint: "Google searches advertiser_disclosed_name and advertiser_legal_name in BigQuery.",
    competitorPlaceholder: "Hikvision, Dahua, Paxton",
    countryCardTitle: "Google regions",
    countryCardSubtitle: "Use Google region_stats.region_code values.",
    countryLabel: "Google region codes",
    countryHint: "Google uses region_stats.region_code, e.g. DE, ES, PL.",
    countryPlaceholder: "ES, DE, PL, BE, NL",
    dateFromLabel: "First shown / active from",
    dateToLabel: "Last shown / active to",
    statusLabel: "Google status",
    dateOptionsSubtitle: "The query includes ads that overlap this date range using first_shown and last_shown.",
    defaultStatus: "ALL",
    statusOptions: [
      { value: "ALL", text: "All ads in selected date range" }
    ],
    fieldsTitle: "Google fields to pull",
    fieldsSubtitle: "Google fields are based on the Transparency Center BigQuery dataset.",
    fields: [
      { key: "creative_id", title: "Ad ID", apiKey: "creative_id", desc: "Google creative ID", type: "required", checked: true },
      { key: "advertiser_disclosed_name", title: "Advertiser name", apiKey: "advertiser_disclosed_name", desc: "Advertiser disclosed name", type: "required", checked: true },
      { key: "advertiser_id", title: "Advertiser ID", apiKey: "advertiser_id", desc: "Google advertiser ID", type: "optional", checked: true },
      { key: "creative_page_url", title: "Creative page URL", apiKey: "creative_page_url", desc: "Google Transparency Center creative page", type: "optional", checked: true },
      { key: "first_shown", title: "First shown", apiKey: "region_stats.first_shown", desc: "First date shown in selected country", type: "optional", checked: true },
      { key: "last_shown", title: "Last shown", apiKey: "region_stats.last_shown", desc: "Last date shown in selected country", type: "optional", checked: true },
      { key: "times_shown", title: "Estimated times shown", apiKey: "times_shown_lower_bound / upper_bound", desc: "Estimated impressions / times shown range, not unique reach", type: "optional", checked: true },
      { key: "surface", title: "Publisher surfaces", apiKey: "surface_serving_stats", desc: "Search / YouTube / Maps / Shopping / Play", type: "optional", checked: true },
      { key: "ad_format_type", title: "Ad format", apiKey: "ad_format_type", desc: "Google ad format type", type: "optional", checked: true },
      { key: "topic", title: "Topic", apiKey: "topic", desc: "Google transparency topic if available", type: "optional", checked: false }
    ],
    payloadAliases: (payload) => ({
      advertiser_name_search: payload.competitors,
      region_codes: payload.countries,
      google_date_overlap_from: payload.date_from,
      google_date_overlap_to: payload.date_to
    })
  },

  linkedin: {
    label: "LinkedIn",
    endpoint: "/linkedin/get_data",
    heroTitle: "Pull LinkedIn Ad Library data.",
    heroCopy: "Use LinkedIn company / advertiser search, impression country distribution and LinkedIn-specific advertiser fields.",
    itemName: "LinkedIn keywords",
    competitorCardTitle: "LinkedIn company / advertiser search",
    competitorCardSubtitle: "Keyword-based search in LinkedIn Ad Library.",
    competitorLabel: "LinkedIn keyword / advertiser search",
    competitorHint: "LinkedIn company / advertiser search may return ads mentioning the competitor, not only ads run by that advertiser.",
    competitorPlaceholder: "hikvision, dahua, paxton",
    countryCardTitle: "LinkedIn countries",
    countryCardSubtitle: "Countries from impression distribution.",
    countryLabel: "Countries from impression distribution",
    countryHint: "LinkedIn filters by impressionsDistributionByCountry.",
    countryPlaceholder: "DE, ES, PL",
    dateFromLabel: "First impression from",
    dateToLabel: "Latest impression to",
    statusLabel: "LinkedIn status",
    dateOptionsSubtitle: "The endpoint filters LinkedIn first/latest impression dates on the backend.",
    defaultStatus: "ALL",
    statusOptions: [
      { value: "ALL", text: "All ads in selected date range" }
    ],
    fieldsTitle: "LinkedIn fields to pull",
    fieldsSubtitle: "LinkedIn fields are based on /rest/adLibrary response fields.",
    fields: [
      { key: "id", title: "Ad ID", apiKey: "adUrl → parsed ad ID", desc: "LinkedIn Ad Library detail ID", type: "required", checked: true },
      { key: "page_name", title: "Page name", apiKey: "details.advertiser.advertiserName", desc: "Advertiser / brand name", type: "required", checked: true },
      { key: "page_id", title: "Page ID", apiKey: "details.advertiser.advertiserUrl", desc: "LinkedIn company/profile URL or extracted ID", type: "optional", checked: true },
      { key: "ad_creative_bodies", title: "Ad copy text", apiKey: "raw creative text if available", desc: "Best-effort text from LinkedIn raw response", type: "best-effort", checked: true },
      { key: "ad_creative_link_titles", title: "Link headline", apiKey: "raw headline/title if available", desc: "Best-effort headline from LinkedIn raw response", type: "best-effort", checked: true },
      { key: "ad_creative_link_captions", title: "Link captions", apiKey: "raw caption/CTA if available", desc: "Best-effort caption / CTA from LinkedIn raw response", type: "best-effort", checked: true },
      { key: "ad_snapshot_url", title: "Creative snapshot URL", apiKey: "adUrl", desc: "LinkedIn Ad Library URL", type: "optional", checked: true },
      { key: "ad_delivery_start_time", title: "Delivery start date", apiKey: "details.adStatistics.firstImpressionAt", desc: "First impression date", type: "optional", checked: true },
      { key: "ad_delivery_stop_time", title: "Delivery end date", apiKey: "details.adStatistics.latestImpressionAt", desc: "Latest impression date", type: "optional", checked: true },
      { key: "impressions", title: "Impressions range", apiKey: "details.adStatistics.totalImpressions", desc: "Estimated low/high impression count", type: "optional", checked: true },
      { key: "spend", title: "Spend range", apiKey: "not available", desc: "LinkedIn Ad Library does not expose public spend range", type: "not available", checked: false, disabled: true },
      { key: "currency", title: "Currency", apiKey: "not available", desc: "Not available without spend data", type: "not available", checked: false, disabled: true },
      { key: "publisher_platforms", title: "Publisher platforms", apiKey: "constant: LinkedIn", desc: "LinkedIn only", type: "optional", checked: false },
      { key: "demographic_distribution", title: "Demographic / targeting", apiKey: "details.adTargeting", desc: "Targeting parameters, not real viewer demographics", type: "optional", checked: false },
      { key: "region_distribution", title: "Region distribution", apiKey: "details.adStatistics.impressionsDistributionByCountry", desc: "Country-level impression distribution", type: "optional", checked: false },
      { key: "languages", title: "Languages", apiKey: "details.adTargeting", desc: "Targeted language if available", type: "optional", checked: false },
      { key: "bylines", title: "Bylines", apiKey: "details.advertiser.adPayer", desc: "Paid by advertiser / payer", type: "optional", checked: false }
    ],
    payloadAliases: (payload) => ({
      linkedin_keywords: payload.competitors,
      impression_country_codes: payload.countries,
      first_impression_from: payload.date_from,
      latest_impression_to: payload.date_to
    })
  }
};

let ACTIVE_PLATFORM = "meta";

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];

function splitCsv(value) {
  return String(value || "")
    .split(",")
    .map(item => item.trim())
    .filter(Boolean);
}

function uniqueList(items) {
  return [...new Set(items.map(item => String(item).trim()).filter(Boolean))];
}

function getCompetitors() {
  return uniqueList(splitCsv($("#comp-inp").value));
}

function getCountries() {
  return uniqueList(splitCsv($("#country-inp").value).map(item => item.toUpperCase()));
}

function getSelectedPlatforms() {
  return [ACTIVE_PLATFORM];
}

function getSelectedFields() {
  return $$(".field-check:checked").map(input => input.value);
}

function renderChips(container, items, emptyText) {
  container.innerHTML = "";

  if (!items.length) {
    const empty = document.createElement("span");
    empty.className = "hint";
    empty.textContent = emptyText;
    container.appendChild(empty);
    return;
  }

  items.slice(0, 80).forEach(item => {
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.textContent = item;
    container.appendChild(chip);
  });
}

function renderFieldsForActivePlatform() {
  const body = $("#fields-body");
  const config = PLATFORM_CONFIG[ACTIVE_PLATFORM];
  const fields = config.fields || [];

  body.innerHTML = `
    <div class="fields-table">
      <div class="fields-row fields-head">
        <div></div>
        <div>Field</div>
        <div>API key / source</div>
        <div>Description</div>
        <div>Type</div>
      </div>
      ${fields.map(field => `
        <label class="fields-row ${field.disabled ? "field-disabled" : ""}">
          <div>
            <input
              class="field-check"
              type="checkbox"
              value="${field.key}"
              ${field.checked ? "checked" : ""}
              ${field.disabled ? "disabled" : ""}
            />
          </div>
          <div>
            <strong>${field.title}</strong>
            <small>${field.key}</small>
          </div>
          <div>${field.apiKey || field.key}</div>
          <div>${field.desc || ""}</div>
          <div><span class="badge">${field.type || "optional"}</span></div>
        </label>
      `).join("")}
    </div>
  `;

  updateCounters();
}

function renderStatusOptions() {
  const config = PLATFORM_CONFIG[ACTIVE_PLATFORM];
  const select = $("#ad-status");

  select.innerHTML = "";

  config.statusOptions.forEach(option => {
    const el = document.createElement("option");
    el.value = option.value;
    el.textContent = option.text;
    el.selected = option.value === config.defaultStatus;
    select.appendChild(el);
  });
}

function updatePlatformText() {
  const config = PLATFORM_CONFIG[ACTIVE_PLATFORM];

  $("#hero-title").textContent = config.heroTitle;
  $("#hero-copy").textContent = config.heroCopy;
  $("#hero-competitor-label").textContent = config.itemName;

  $("#platform-badge").textContent = `${config.label} selected`;

  $("#competitor-card-title").textContent = config.competitorCardTitle;
  $("#competitor-card-subtitle").textContent = config.competitorCardSubtitle;
  $("#competitor-label").textContent = config.competitorLabel;
  $("#competitor-hint").textContent = config.competitorHint;
  $("#comp-inp").placeholder = config.competitorPlaceholder;

  $("#country-card-title").textContent = config.countryCardTitle;
  $("#country-card-subtitle").textContent = config.countryCardSubtitle;
  $("#country-label").textContent = config.countryLabel;
  $("#country-hint").textContent = config.countryHint;
  $("#country-inp").placeholder = config.countryPlaceholder;

  $("#date-from-label").textContent = config.dateFromLabel;
  $("#date-to-label").textContent = config.dateToLabel;
  $("#status-label").textContent = config.statusLabel;
  $("#date-options-subtitle").textContent = config.dateOptionsSubtitle;

  $("#fields-title").textContent = config.fieldsTitle;
  $("#fields-subtitle").textContent = config.fieldsSubtitle;

  $("#save-comp-list").textContent = `Save ${config.label} list`;
  $("#use-comp-list").textContent = `Use saved ${config.label} list`;
  $("#save-country-list").textContent = `Save ${config.label} countries`;
  $("#use-country-list").textContent = `Use saved ${config.label} countries`;
  $("#comp-list-name").placeholder = `List name, e.g. ${config.label} competitors`;
  $("#country-list-name").placeholder = `List name, e.g. ${config.label} countries`;

  $("#submit-btn").textContent = `Pull ${config.label} data`;
}

function updateCounters() {
  const competitors = getCompetitors();
  const countries = getCountries();
  const fields = getSelectedFields();

  renderChips($("#comp-preview"), competitors, "No items yet.");
  renderChips($("#country-preview"), countries, "No countries yet.");

  $("#hero-platform-count").textContent = "1";
  $("#hero-competitor-count").textContent = competitors.length;
  $("#hero-country-count").textContent = countries.length;
  $("#sel-count").textContent = `${fields.length} selected`;
}

function syncPlatformCards() {
  $$(".platform-card").forEach(card => {
    const platform = card.dataset.platform;
    const input = card.querySelector("input[type='checkbox']");

    if (input) {
      input.checked = platform === ACTIVE_PLATFORM;
    }

    card.classList.toggle("selected", platform === ACTIVE_PLATFORM);
  });

  updateCounters();
}

function setActivePlatform(platform) {
  if (!PLATFORM_CONFIG[platform]) return;

  ACTIVE_PLATFORM = platform;
  syncPlatformCards();
  updatePlatformText();
  renderStatusOptions();
  renderFieldsForActivePlatform();
  updateCounters();
  loadSavedLists();
}

function addRegion(name) {
  const existing = getCountries();
  const next = uniqueList([...existing, ...(REGIONS[name] || [])]);
  $("#country-inp").value = next.join(", ");
  updateCounters();
}

function clearCountries() {
  $("#country-inp").value = "";
  updateCounters();
}

function setDefaultDatesToCurrentQuarter() {
  const now = new Date();
  const year = now.getFullYear();
  const quarter = Math.floor(now.getMonth() / 3);
  const start = new Date(year, quarter * 3, 1);
  const end = new Date(year, quarter * 3 + 3, 0);

  const fmt = date => date.toISOString().slice(0, 10);
  $("#date-from").value = fmt(start);
  $("#date-to").value = fmt(end);
}

function buildPayload(platform = ACTIVE_PLATFORM) {
  const config = PLATFORM_CONFIG[platform];

  const basePayload = {
    platform,
    competitors: getCompetitors(),
    countries: getCountries(),
    date_from: $("#date-from").value,
    date_to: $("#date-to").value,
    ad_status: $("#ad-status").value,
    output_format: $("#out-fmt").value,
    fields: getSelectedFields()
  };

  if (platform === "meta") {
    basePayload.token = $("#meta-key").value.trim();
    basePayload.access_token = $("#meta-key").value.trim();
  }

  if (platform === "linkedin") {
    const linkedinKeyInput = $("#linkedin-key");
    const linkedinToken = linkedinKeyInput ? linkedinKeyInput.value.trim() : "";

    basePayload.token = linkedinToken;
    basePayload.access_token = linkedinToken;

    // Default: do not include ads where the searched company is only mentioned in the creative.
    // Backend will keep ads where advertiser_name or ad_payer contains the searched company name.
    basePayload.match_mode = "likely_competitor_only";
  }

  return {
    ...basePayload,
    ...config.payloadAliases(basePayload)
  };
}

function validatePayloadBase() {
  const config = PLATFORM_CONFIG[ACTIVE_PLATFORM];
  const competitors = getCompetitors();
  const countries = getCountries();
  const dateFrom = $("#date-from").value;
  const dateTo = $("#date-to").value;

  if (!competitors.length) return `Add at least one ${config.itemName}.`;
  if (!countries.length) return "Add at least one country.";
  if (!dateFrom || !dateTo) return "Select date_from and date_to.";
  if (dateFrom > dateTo) return `${config.dateFromLabel} cannot be after ${config.dateToLabel}.`;

  const invalidCountry = countries.find(country => !/^[A-Z]{2}$/.test(country));
  if (invalidCountry) return `Invalid country code: ${invalidCountry}`;

  return null;
}

function setLoading(isLoading) {
  const config = PLATFORM_CONFIG[ACTIVE_PLATFORM];

  $("#submit-btn").disabled = isLoading;
  $("#preview-payload").disabled = isLoading;
  $("#submit-btn").textContent = isLoading ? "Pulling..." : `Pull ${config.label} data`;
}

function showResultCard({ platform, ok, title, body, raw }) {
  $("#results-card").classList.remove("hidden");

  const card = document.createElement("div");
  card.className = "result-card";
  card.innerHTML = `
    <div class="result-head">
      <strong>${platform.toUpperCase()} — ${title}</strong>
      <span class="${ok ? "result-ok" : "result-error"}">${ok ? "OK" : "ERROR"}</span>
    </div>
    <div class="result-body">
      <p>${body}</p>
      ${raw ? `<pre>${escapeHtml(raw)}</pre>` : ""}
    </div>
  `;

  $("#results").prepend(card);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");

  a.href = url;
  a.download = filename;

  document.body.appendChild(a);
  a.click();
  a.remove();

  URL.revokeObjectURL(url);
}

function getFilenameFromHeaders(response, fallback) {
  const disposition = response.headers.get("content-disposition") || "";
  const match = disposition.match(/filename="?([^";]+)"?/i);
  return match ? match[1] : fallback;
}

async function callEndpoint(platform = ACTIVE_PLATFORM) {
  const endpoint = PLATFORM_CONFIG[platform].endpoint;
  const payload = buildPayload(platform);

  const response = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  const contentType = response.headers.get("content-type") || "";

  if (!response.ok) {
    let errorText = "";

    try {
      errorText = contentType.includes("application/json")
        ? JSON.stringify(await response.json(), null, 2)
        : await response.text();
    } catch (err) {
      errorText = response.statusText;
    }

    throw new Error(errorText || `${response.status} ${response.statusText}`);
  }

  if (
    contentType.includes("text/csv") ||
    contentType.includes("application/vnd") ||
    contentType.includes("application/octet-stream")
  ) {
    const blob = await response.blob();
    const ext = contentType.includes("csv") ? "csv" : "xlsx";
    const filename = getFilenameFromHeaders(response, `${platform}_ads_export.${ext}`);

    downloadBlob(blob, filename);

    return { downloaded: true, filename };
  }

  if (contentType.includes("application/json")) {
    return await response.json();
  }

  return { text: await response.text() };
}

async function handleSubmit(event) {
  event.preventDefault();

  const validationError = validatePayloadBase();

  if (validationError) {
    $("#status-text").innerHTML = `<strong>Fix this:</strong> ${validationError}`;
    return;
  }

  const platform = ACTIVE_PLATFORM;
  const config = PLATFORM_CONFIG[platform];

  setLoading(true);
  $("#status-text").innerHTML = `<strong>Running pull.</strong> Calling ${config.label} endpoint...`;

  try {
    const result = await callEndpoint(platform);
    const counts = result.counts ? `Counts: ${JSON.stringify(result.counts)}` : "Response received.";

    showResultCard({
      platform,
      ok: true,
      title: result.downloaded ? "download started" : "response received",
      body: result.downloaded ? `Downloaded ${result.filename}.` : counts,
      raw: result.downloaded ? "" : JSON.stringify(result, null, 2).slice(0, 12000)
    });

    $("#status-text").innerHTML = `<strong>Done.</strong> ${config.label} endpoint completed successfully.`;
  } catch (error) {
    showResultCard({
      platform,
      ok: false,
      title: "request failed",
      body: "Endpoint returned an error.",
      raw: error.message
    });

    $("#status-text").innerHTML = `<strong>Failed.</strong> ${config.label} endpoint returned an error.`;
  }

  setLoading(false);
}

function previewPayload() {
  const validationError = validatePayloadBase();

  if (validationError) {
    $("#status-text").innerHTML = `<strong>Fix this:</strong> ${validationError}`;
    return;
  }

  showResultCard({
    platform: ACTIVE_PLATFORM,
    ok: true,
    title: "payload preview",
    body: "This is what the frontend will send for the selected platform.",
    raw: JSON.stringify(buildPayload(ACTIVE_PLATFORM), null, 2)
  });
}

let SAVED_LISTS = {
  competitors: [],
  countries: []
};

function buildSavedListsUrl(type) {
  const params = new URLSearchParams({
    type,
    platform: ACTIVE_PLATFORM
  });

  return `/saved-lists?${params.toString()}`;
}

async function loadSavedLists() {
  const [competitorsRes, countriesRes] = await Promise.all([
    fetch(buildSavedListsUrl("competitors")),
    fetch(buildSavedListsUrl("countries"))
  ]);

  const competitorsData = await competitorsRes.json();
  const countriesData = await countriesRes.json();

  SAVED_LISTS.competitors = competitorsData.ok ? filterListsByPlatform(competitorsData.data) : [];
  SAVED_LISTS.countries = countriesData.ok ? filterListsByPlatform(countriesData.data) : [];

  renderSavedListSelect("competitors");
  renderSavedListSelect("countries");
}

function filterListsByPlatform(items) {
  return (items || []).filter(item => !item.platform || item.platform === ACTIVE_PLATFORM);
}

function renderSavedListSelect(type) {
  const config = PLATFORM_CONFIG[ACTIVE_PLATFORM];
  const selectId = type === "competitors" ? "comp-saved-list" : "country-saved-list";
  const label = type === "competitors" ? `${config.label} list` : `${config.label} countries`;
  const select = document.getElementById(selectId);

  select.innerHTML = `<option value="">Choose saved ${label}</option>`;

  SAVED_LISTS[type].forEach(item => {
    const option = document.createElement("option");
    option.value = item.id;
    option.textContent = `${item.name} (${item.items.length})`;
    select.appendChild(option);
  });
}

function getSavedListItems(type) {
  if (type === "competitors") {
    return getCompetitors();
  }

  return getCountries();
}

function getSavedListName(type) {
  const inputId = type === "competitors" ? "comp-list-name" : "country-list-name";
  return document.getElementById(inputId).value.trim();
}

async function saveCurrentList(type) {
  const name = getSavedListName(type);
  const items = getSavedListItems(type);

  if (!name) {
    alert("List name is required.");
    return;
  }

  if (!items.length) {
    alert("List is empty.");
    return;
  }

  const res = await fetch("/saved-lists", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      type,
      platform: ACTIVE_PLATFORM,
      name,
      items
    })
  });

  const data = await res.json();

  if (!data.ok) {
    alert(data.error || "Failed to save list.");
    return;
  }

  await loadSavedLists();

  const selectId = type === "competitors" ? "comp-saved-list" : "country-saved-list";
  document.getElementById(selectId).value = data.data.id;

  alert("List saved.");
}

function useSavedList(type) {
  const selectId = type === "competitors" ? "comp-saved-list" : "country-saved-list";
  const inputId = type === "competitors" ? "comp-inp" : "country-inp";

  const selectedId = document.getElementById(selectId).value;
  const savedList = SAVED_LISTS[type].find(item => item.id === selectedId);

  if (!savedList) {
    alert("Choose saved list first.");
    return;
  }

  document.getElementById(inputId).value = savedList.items.join(", ");

  updateCounters();
}

async function deleteSavedList(type) {
  const selectId = type === "competitors" ? "comp-saved-list" : "country-saved-list";
  const selectedId = document.getElementById(selectId).value;

  if (!selectedId) {
    alert("Choose saved list first.");
    return;
  }

  if (!confirm("Delete this saved list?")) {
    return;
  }

  const res = await fetch(`/saved-lists/${selectedId}`, {
    method: "DELETE"
  });

  const data = await res.json();

  if (!data.ok) {
    alert(data.error || "Failed to delete list.");
    return;
  }

  await loadSavedLists();

  alert("List deleted.");
}

function init() {
  setDefaultDatesToCurrentQuarter();
  setActivePlatform("meta");

  $$(".platform-card").forEach(card => {
    card.addEventListener("click", event => {
      if (event.target.matches("input[type='password'], input[type='text']")) return;

      const platform = card.dataset.platform;
      setActivePlatform(platform);
    });
  });

  $$(".rbtn[data-region]").forEach(button => {
    button.addEventListener("click", () => addRegion(button.dataset.region));
  });

  $("#clear-countries").addEventListener("click", clearCountries);
  $("#comp-inp").addEventListener("input", updateCounters);
  $("#country-inp").addEventListener("input", updateCounters);
  $("#fields-body").addEventListener("change", updateCounters);
  $("#pull-form").addEventListener("submit", handleSubmit);
  $("#preview-payload").addEventListener("click", previewPayload);
  $("#clear-results").addEventListener("click", () => {
    $("#results").innerHTML = "";
    $("#results-card").classList.add("hidden");
  });

  document.getElementById("save-comp-list").addEventListener("click", () => {
    saveCurrentList("competitors");
  });

  document.getElementById("use-comp-list").addEventListener("click", () => {
    useSavedList("competitors");
  });

  document.getElementById("delete-comp-list").addEventListener("click", () => {
    deleteSavedList("competitors");
  });

  document.getElementById("save-country-list").addEventListener("click", () => {
    saveCurrentList("countries");
  });

  document.getElementById("use-country-list").addEventListener("click", () => {
    useSavedList("countries");
  });

  document.getElementById("delete-country-list").addEventListener("click", () => {
    deleteSavedList("countries");
  });
}

init();
