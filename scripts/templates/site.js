"use strict";

// All records are embedded because local file pages cannot reliably fetch CSVs.
const data = JSON.parse(document.getElementById("tracker-data").textContent);
const projectById = new Map();
const evidenceByRecord = new Map();
for (const project of data.projects) projectById.set(project.project_id, project);
for (const item of data.evidence) {
  if (!evidenceByRecord.has(item.record_id)) evidenceByRecord.set(item.record_id, []);
  evidenceByRecord.get(item.record_id).push(item);
}
const state = {
  tab: "company",
  sort: {deals: {field: "date", direction: -1}, projects: {field: "name", direction: 1}},
  expanded: new Set()
};
const statusColors = {
  operational: "#35485e", under_construction: "#667f9c", announced: "#a08a63",
  permitting: "#817c93", paused: "#9b8074", cancelled: "#936e74", unreported: "#8b929c"
};
const tagLabels = {
  pe_infra_pension_backed: "PE / infra / pension",
  recent_transaction: "Recent transaction", large_scale: "Large scale",
  early_stage: "Early stage", ai_focused: "AI focused", hyperscaler_linked: "Hyperscaler linked"
};
let mapView = null;
let markerGroup = null;
let provinceLayer = null;
let mapLoadPromise = null;
let mapAssetsReady = false;
const projectMarkers = new Map();

/** Short DOM helper; source values always become text, never executable HTML. */
function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

/** Keep blanks visibly distinct from reported zeroes. */
function label(value) {
  return value ? value.replaceAll("_", " ") : "Unreported";
}

/** A blank semicolon cell has no categories. */
function values(value) {
  return value ? value.split(";") : [];
}

/** Search accents flexibly without changing the source records. */
function searchText(value) {
  return value.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
}

/** Group reported digits for reading without abbreviating or rounding them. */
function numberText(value) {
  if (value === "" || value === null || value === undefined) return "—";
  const parts = String(value).split(".");
  parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  return parts.join(".");
}

/** The MW type accompanies every displayed capacity. */
function capacityText(project) {
  if (!project.capacity_mw) return "MW unreported";
  return numberText(project.capacity_mw) + " MW · " + project.capacity_mw_type;
}

/** Preserve city versus province precision beside the place name. */
function locationText(project) {
  const place = [project.city, project.province].filter(Boolean).join(", ");
  return (place || "Location unreported") + " · " + (project.geo_precision || "unreported") + " precision";
}

/** Raw coordinate digits retain their precision warning when displayed. */
function coordinateText(project) {
  if (!project.lat || !project.lon) return "Coordinates unreported";
  return project.lat + ", " + project.lon + " · " + project.geo_precision + " precision";
}

/** Currency codes remain explicit, including CAD versus USD. */
function moneyText(amount, currency) {
  if (!amount) return "—";
  return (currency || "currency unreported") + " " + numberText(amount);
}

/** Build a safe public-source link even if future imported data is malformed. */
function sourceLink(url, text) {
  if (!/^https?:\/\//.test(url)) return element("span", text);
  const link = element("a", text);
  link.href = url;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

/** Summary figures describe the full dataset, not the active filters. */
function renderHeader() {
  const summary = data.summary;
  const count = summary.counts;
  document.getElementById("as-of").textContent = "As of " + summary.as_of;
  const percentage = summary.evidence.verified_percent;
  const metrics = [
    ["Transactions", count.deals], ["Projects", count.projects], ["Provinces", count.provinces],
    ["Evidence rows", count.evidence_rows], ["Quotes verified", percentage === null ? "N/A" : percentage.toFixed(2) + "%"]
  ];
  for (const item of metrics) {
    const card = element("div", undefined, "metric");
    card.append(element("strong", numberText(item[1])), element("span", item[0] + " · full dataset"));
    document.getElementById("metrics").append(card);
  }
  for (const kind of Object.keys(summary.capacity_mw)) {
    const item = summary.capacity_mw[kind];
    document.getElementById("power-totals").append(element("span", numberText(item.total) + " MW · " + kind));
  }
  document.getElementById("deals-total").textContent = count.deals;
  document.getElementById("projects-total").textContent = count.projects;
  document.getElementById("recent-window").textContent = summary.deal_activity.window_start + " through " + summary.as_of;
  document.getElementById("source-dates").textContent = "Source snapshots accessed: " + summary.evidence.accessed_dates.join(", ") + ". Text verification is not certification of claims.";
  for (const kind of Object.keys(summary.deals.by_type)) {
    document.getElementById("type-counts").append(element("span", summary.deals.by_type[kind] + " " + label(kind)));
  }
}

/** Populate dropdowns from computed category counts, including unreported values. */
function addOptions(id, counts) {
  const select = document.getElementById(id);
  for (const value of Object.keys(counts).sort()) {
    const option = element("option", (tagLabels[value] || label(value)) + " (" + counts[value] + ")");
    option.value = value;
    select.append(option);
  }
}

/** Use one shared set of project filters across Deals, Projects and Map. */
function readFilters() {
  const filters = {};
  const names = ["search", "province", "deal-type", "deal-status", "project-status", "backer-type", "use-case", "tag"];
  for (const name of names) filters[name] = document.getElementById("filter-" + name).value;
  filters.backed = document.getElementById("filter-backed").checked;
  filters.recent = document.getElementById("filter-recent").checked;
  return filters;
}

/** Unreported matches a blank source field, not a guessed classification. */
function matchesCategory(value, selected, multiple) {
  if (!selected) return true;
  if (selected === "unreported") return !value;
  return multiple ? values(value).includes(selected) : value === selected;
}

/** All selected project constraints must match the same project. */
function matchesProjectFilters(project, filters) {
  const tags = values(project.auto_tags);
  if (filters.backed && !tags.includes("pe_infra_pension_backed")) return false;
  if (filters.recent && !tags.includes("recent_transaction")) return false;
  return matchesCategory(project.province, filters.province, false) &&
    matchesCategory(project.status, filters["project-status"], false) &&
    matchesCategory(project.backer_types, filters["backer-type"], true) &&
    matchesCategory(project.use_case, filters["use-case"], true) &&
    matchesCategory(project.auto_tags, filters.tag, true);
}

/** Unlinked deals are visible until the user asks for a project-specific filter. */
function hasProjectFilters(filters) {
  return filters.backed || filters.recent || filters.province || filters["project-status"] ||
    filters["backer-type"] || filters["use-case"] || filters.tag;
}

/** Search the record and any explicitly linked project data. */
function matchesSearch(rows, query) {
  const text = rows.map(function (row) { return Object.values(row).join(" "); }).join(" ");
  return searchText(text).includes(searchText(query));
}

/** Project links come from the CSV, never from a name similarity guess. */
function linkedProjects(deal) {
  return values(deal.project_ids).map(function (id) { return projectById.get(id); }).filter(Boolean);
}

/** Filtered display counts are computed from embedded rows, not typed into the page. */
function visibleProjects() {
  const filters = readFilters();
  return data.projects.filter(function (project) {
    return matchesProjectFilters(project, filters) && matchesSearch([project], filters.search);
  });
}

/** Date-related project tags do not silently change the meaning of an individual deal date. */
function visibleDeals() {
  const filters = readFilters();
  return data.deals.filter(function (deal) {
    const linked = linkedProjects(deal);
    if (hasProjectFilters(filters) && !linked.some(function (project) { return matchesProjectFilters(project, filters); })) return false;
    return matchesCategory(deal.deal_type, filters["deal-type"], false) &&
      matchesCategory(deal.status, filters["deal-status"], false) &&
      matchesSearch([deal].concat(linked), filters.search);
  });
}

/** Put blanks last in either direction; sort capacity and amounts numerically. */
function sortedRows(rows, table) {
  const sorting = state.sort[table];
  return rows.slice().sort(function (left, right) {
    const a = left[sorting.field];
    const b = right[sorting.field];
    if (!a && b) return 1;
    if (a && !b) return -1;
    let comparison;
    if (sorting.field === "capacity_mw" || sorting.field === "value_amount") {
      // Amount order stays within currency; currencies are never converted.
      const currencyOrder = (left.value_currency || "").localeCompare(right.value_currency || "");
      comparison = currencyOrder || Number(a) - Number(b);
    } else {
      comparison = a.localeCompare(b, "en", {numeric: true});
    }
    return comparison * sorting.direction;
  });
}

/** A visible badge retains the source status rather than inferring progress. */
function statusBadge(value) {
  return element("span", label(value), "badge " + (value || "unreported"));
}

/** Keep the two priority tags visually distinct in record rows. */
function tagsNode(project) {
  const node = element("div");
  for (const tag of values(project.auto_tags)) {
    const priority = tag === "pe_infra_pension_backed" || tag === "recent_transaction";
    const badge = element("span", tagLabels[tag] || label(tag), "tag" + (priority ? " priority-tag" : ""));
    badge.title = tag;
    node.append(badge);
  }
  if (!project.auto_tags) node.textContent = "—";
  return node;
}

/** Evidence is revealed by an actual keyboard-operable button. */
function toggleButton(recordId) {
  const count = (evidenceByRecord.get(recordId) || []).length;
  const button = element("button", "Evidence (" + count + ")", "row-toggle");
  button.dataset.record = recordId;
  button.setAttribute("aria-controls", "details-" + recordId);
  button.setAttribute("aria-expanded", String(state.expanded.has(recordId)));
  button.addEventListener("click", function () { toggleRecord(recordId); });
  return button;
}

/** Follow a linked project while clearing filters that could otherwise conceal it. */
function projectLink(project) {
  const button = element("button", project.project_id + " · " + project.name, "project-link");
  button.addEventListener("click", function () { openProject(project.project_id); });
  return button;
}

/** Deals expose project power type and location precision beside each linked record. */
function projectReferences(deal) {
  const node = element("div");
  for (const project of linkedProjects(deal)) {
    const block = element("div", undefined, "project-reference");
    block.append(projectLink(project), element("span", capacityText(project), "cell-sub"), element("span", locationText(project), "cell-sub"));
    node.append(block);
  }
  if (!deal.project_ids) node.textContent = "—";
  return node;
}

/** Assemble a deal row without embedding source strings in markup. */
function dealRow(deal) {
  const row = element("tr", undefined, "record-row");
  row.id = "deal-" + deal.deal_id;
  row.dataset.record = deal.deal_id;
  const dateCell = element("td");
  dateCell.append(element("span", deal.date || "—", "cell-main"), element("span", deal.deal_id, "cell-sub"));
  const description = element("td");
  description.append(element("span", deal.summary || "—", "cell-main"), element("span", label(deal.deal_type), "cell-sub"), toggleButton(deal.deal_id));
  const parties = element("td");
  parties.append(element("span", deal.acquirer_investor || "—", "cell-main"), element("span", "Counterparty: " + (deal.target_counterparty || "—"), "cell-sub"));
  const amount = element("td", moneyText(deal.value_amount, deal.value_currency), "amount");
  const status = element("td");
  status.append(statusBadge(deal.status));
  const links = element("td");
  links.append(projectReferences(deal));
  row.append(dateCell, description, parties, amount, status, links);
  return row;
}

/** Location and capacity each carry their qualification in the main table. */
function projectRow(project) {
  const row = element("tr", undefined, "record-row");
  row.id = "project-" + project.project_id;
  row.dataset.record = project.project_id;
  const name = element("td");
  name.append(element("span", project.name, "cell-main"), element("span", project.project_id, "cell-sub"), toggleButton(project.project_id));
  const owners = element("td");
  owners.append(element("span", project.developer_operator || "—", "cell-main"), element("span", "Backers: " + (values(project.owners_backers).join("; ") || "—"), "cell-sub"));
  const place = element("td", locationText(project));
  const capacity = element("td", capacityText(project));
  const status = element("td");
  status.append(statusBadge(project.status));
  const tags = element("td");
  tags.append(tagsNode(project));
  row.append(name, owners, place, capacity, status, tags);
  return row;
}

/** Full record details show every CSV field, while keeping units beside numbers. */
function fieldText(field, record) {
  const value = record[field];
  if (!value) return "—";
  if (field === "capacity_mw") return capacityText(record);
  if (field === "lat" || field === "lon") return value + " · " + record.geo_precision + " precision";
  if (field === "city" || field === "province") return value + " · " + record.geo_precision + " precision";
  if (field === "investment_amount") return moneyText(value, record.investment_currency);
  if (field === "value_amount") return moneyText(value, record.value_currency);
  return value;
}

/** Show quoted field values with the same MW and location context as their record. */
function evidenceValue(item, record) {
  if (item.field === "capacity_mw") return item.value + " MW · record type: " + record.capacity_mw_type;
  if (item.field === "city" || item.field === "province") return item.value + " · " + record.geo_precision + " precision";
  if (item.field === "investment_amount") return moneyText(item.value, record.investment_currency);
  if (item.field === "value_amount") return moneyText(item.value, record.value_currency);
  return item.value;
}

/** Quote strings remain verbatim; any older/component evidence is explicitly distinguished. */
function evidenceCard(item, record) {
  const card = element("li", undefined, "evidence-item");
  card.dataset.evidence = item.evidence_id;
  card.append(element("strong", item.evidence_id + " · " + label(item.field) + ": " + evidenceValue(item, record)));
  if (item.value !== record[item.field]) {
    card.append(element("p", "Evidence value differs from the current field; see the record notes. Current value: " + fieldText(item.field, record), "evidence-difference"));
  }
  card.append(element("blockquote", item.quote), sourceLink(item.source_url, item.source_name));
  card.append(element("p", label(item.source_type) + " · Published: " + (item.published_date || "unreported") + " · Accessed: " + item.accessed_date + " · " + item.check_status, "evidence-meta"));
  return card;
}

/** Build detail content once on demand, keeping initial page work modest. */
function detailContent(table, record) {
  const recordId = record[table === "projects" ? "project_id" : "deal_id"];
  const container = element("div", undefined, "record-details");
  container.append(element("h3", recordId + " · Record and evidence"));
  const fields = element("dl", undefined, "record-fields");
  for (const field of data.columns[table]) {
    const group = element("div");
    group.append(element("dt", label(field)), element("dd", fieldText(field, record)));
    fields.append(group);
  }
  container.append(fields);
  const list = element("ul", undefined, "evidence-list");
  for (const item of evidenceByRecord.get(recordId) || []) list.append(evidenceCard(item, record));
  container.append(list);
  return container;
}

/** A separate table row avoids invalid nested table/summary markup. */
function detailsRow(table, record) {
  const recordId = record[table === "projects" ? "project_id" : "deal_id"];
  const row = element("tr", undefined, "details-row");
  row.id = "details-" + recordId;
  row.hidden = !state.expanded.has(recordId);
  const cell = element("td");
  cell.colSpan = 6;
  if (!row.hidden) cell.append(detailContent(table, record));
  row.append(cell);
  return row;
}

/** Toggle in place so keyboard focus stays on the evidence button. */
function toggleRecord(recordId) {
  const table = recordId.startsWith("P") ? "projects" : "deals";
  const record = data[table].find(function (row) { return (row.project_id || row.deal_id) === recordId; });
  const detail = document.getElementById("details-" + recordId);
  const button = document.querySelector('button[data-record="' + recordId + '"]');
  const open = !state.expanded.has(recordId);
  if (open) state.expanded.add(recordId);
  else state.expanded.delete(recordId);
  if (open && !detail.firstChild.hasChildNodes()) detail.firstChild.append(detailContent(table, record));
  detail.hidden = !open;
  button.setAttribute("aria-expanded", String(open));
}

/** Render filtered records with sortable headers and a useful empty state. */
function renderTable(table, records) {
  const body = document.getElementById(table + "-body");
  body.replaceChildren();
  for (const record of sortedRows(records, table)) {
    const row = table === "deals" ? dealRow(record) : projectRow(record);
    row.addEventListener("click", function (event) {
      if (!event.target.closest("button,a")) toggleRecord(record.project_id || record.deal_id);
    });
    body.append(row, detailsRow(table, record));
  }
  if (!records.length) {
    const row = element("tr");
    const cell = element("td", "No records match. Clear a filter or try another search.", "empty");
    cell.colSpan = 6;
    row.append(cell);
    body.append(row);
  }
  for (const button of document.querySelectorAll('[data-sort-table="' + table + '"]')) {
    const selected = state.sort[table].field === button.dataset.sort;
    button.parentElement.setAttribute("aria-sort", selected ? (state.sort[table].direction === 1 ? "ascending" : "descending") : "none");
  }
}

/** Load a pinned asset only for Map, leaving the tables independent of the CDN. */
function loadMapAsset(name, stylesheet) {
  const asset = data.map_assets[name];
  return new Promise(function (resolve, reject) {
    const node = document.createElement(stylesheet ? "link" : "script");
    node.integrity = asset.integrity;
    node.crossOrigin = "anonymous";
    if (stylesheet) {
      node.rel = "stylesheet";
      node.href = asset.url;
    } else {
      node.src = asset.url;
    }
    const timeout = setTimeout(function () {
      node.remove();
      reject(new Error("Map asset timed out: " + name));
    }, 15000);
    node.onload = function () { clearTimeout(timeout); resolve(); };
    node.onerror = function () {
      clearTimeout(timeout);
      node.remove();
      reject(new Error("Map asset unavailable: " + name));
    };
    document.head.append(node);
  });
}

/** Load Leaflet before its plugin; CSS is needed before fitting the map viewport. */
async function loadMapAssets() {
  await Promise.all([loadMapAsset("leaflet_css", true), loadMapAsset("cluster_css", true)]);
  await loadMapAsset("leaflet_js", false);
  await loadMapAsset("cluster_js", false);
}

/** Cluster count is a display total, not a new project or a surveyed location. */
function clusterIcon(cluster) {
  const count = cluster.getChildCount();
  const text = String(count);
  let size = 34;
  if (count >= 10) size = 40;
  if (count >= 100) size = 48;
  // Extra digits must never outgrow the circle if the dataset expands.
  size = Math.max(size, text.length * 8 + 20);
  const labelNode = element("span", text, "project-cluster-count");
  labelNode.setAttribute("aria-label", count + " projects; click to zoom or expand");
  return L.divIcon({html: labelNode, className: "project-cluster", iconSize: [size, size], iconAnchor: [size / 2, size / 2]});
}

/** Highlight the explicit province filter, even when other filters leave no markers. */
function provinceStyle(feature) {
  const selected = document.getElementById("filter-province").value === feature.properties.province;
  return {color: "#c5c9ce", weight: 0.8, opacity: 1,
    fillColor: selected ? "#dfe5eb" : "#fafbfc", fillOpacity: 1};
}

/** Embedded public-domain geometry supplies a light basemap for local-file use. */
function createMap() {
  mapView = L.map("canada-map", {minZoom: 2, maxZoom: 18, scrollWheelZoom: false});
  mapView.setView([56, -96], 3);
  const boundaryPane = mapView.createPane("province-boundaries");
  boundaryPane.style.zIndex = "350";
  boundaryPane.style.pointerEvents = "none";
  provinceLayer = L.geoJSON(data.boundaries, {
    pane: "province-boundaries",
    interactive: false,
    style: provinceStyle
  }).addTo(mapView);
  markerGroup = L.markerClusterGroup({
    zoomToBoundsOnClick: true,
    spiderfyOnMaxZoom: true,
    showCoverageOnHover: false,
    spiderfyDistanceMultiplier: 1.5,
    iconCreateFunction: clusterIcon
  });
  mapView.addLayer(markerGroup);
}

/** One project's exact values and qualifications travel together into its popup. */
function mapProjectCard(project) {
  const card = element("article", undefined, "map-popup");
  card.append(element("strong", project.project_id + " · " + project.name));
  card.append(element("p", locationText(project)), element("p", coordinateText(project)));
  card.append(element("p", project.developer_operator || "Operator unreported"));
  card.append(element("p", "Backers: " + (values(project.owners_backers).join("; ") || "unreported")));
  card.append(element("p", capacityText(project)), statusBadge(project.status), tagsNode(project), projectLink(project));
  return card;
}

/** The adjacent panel also works if the user cannot load the map libraries. */
function showMapProject(project) {
  const panel = document.getElementById("map-selection");
  panel.replaceChildren(element("h3", "Selected project"), mapProjectCard(project));
}

/** Never offset stored coordinates to separate coincident projects. */
function mapMarker(project) {
  const dot = element("span", undefined, "project-dot " + project.geo_precision);
  dot.style.setProperty("--marker-color", statusColors[project.status || "unreported"]);
  const size = project.geo_precision === "province" ? 20 : 16;
  const icon = L.divIcon({html: dot, className: "project-marker-icon", iconSize: [size, size], iconAnchor: [size / 2, size / 2]});
  const title = project.project_id + " · " + project.name + " · " + locationText(project);
  const marker = L.marker([Number(project.lat), Number(project.lon)], {icon: icon, title: title, alt: title, keyboard: true});
  marker.bindPopup(mapProjectCard(project), {maxWidth: 330});
  marker.on("click", function () { showMapProject(project); });
  return marker;
}

/** zoomToShowLayer expands or spiderfies a cluster before opening the chosen marker. */
function selectMapProject(project) {
  showMapProject(project);
  const marker = projectMarkers.get(project.project_id);
  if (markerGroup && marker) {
    markerGroup.zoomToShowLayer(marker, function () { marker.openPopup(); });
  }
}

/** Fit the visible set, including coarse province points, after the tab is visible. */
function fitMap() {
  mapView.invalidateSize();
  const bounds = markerGroup.getBounds();
  if (bounds.isValid()) mapView.fitBounds(bounds, {padding: [35, 35], maxZoom: 8});
}

/** Replace markers as a group so a filter never leaves hidden records in clusters. */
function updateMapMarkers(projects) {
  markerGroup.clearLayers();
  projectMarkers.clear();
  for (const project of projects) {
    if (!project.lat || !project.lon) continue;
    const marker = mapMarker(project);
    projectMarkers.set(project.project_id, marker);
    markerGroup.addLayer(marker);
  }
  fitMap();
}

/** A failed CDN request has a visible fallback and never stops local record review. */
function startMapLoading() {
  if (mapLoadPromise) return;
  document.getElementById("map-status").textContent = "Loading map libraries… Project records remain available below.";
  mapLoadPromise = loadMapAssets().then(function () {
    mapAssetsReady = true;
    if (state.tab === "map") renderMap(visibleProjects());
  }).catch(function () {
    document.getElementById("map-status").textContent = "Map unavailable: the CDN libraries could not load. Check internet access and reload this file. Every project and its evidence remain available in the list and Projects tab.";
  });
}

/** The list is an individual route to every project, including coincident markers. */
function renderMap(projects) {
  const list = document.getElementById("map-project-list");
  list.replaceChildren();
  for (const project of projects) {
    const button = element("button");
    button.append(element("strong", project.project_id + " · " + project.name), element("span", locationText(project), "cell-sub"));
    button.addEventListener("click", function () { selectMapProject(project); });
    list.append(button);
  }
  if (!projects.length) list.append(element("p", "No projects match these filters."));
  document.getElementById("map-selection").replaceChildren(element("h3", "Explore a location"), element("p", "Select a marker or a project below. Expanding a cluster changes the display only, not the recorded coordinates."));
  if (state.tab !== "map") return;
  if (!mapAssetsReady) { startMapLoading(); return; }
  if (!mapView) createMap();
  provinceLayer.setStyle(provinceStyle);
  updateMapMarkers(projects);
  document.getElementById("map-status").textContent = projects.length + " project markers. Click a numbered cluster to zoom or expand. Light outlines show provinces and territories; a province filter highlights the selected area. Boundaries are approximate, not site detail.";
}

/** Status meanings are always visible without relying on color alone. */
function renderLegend() {
  for (const status of Object.keys(data.summary.projects.by_status)) {
    const labelNode = element("span");
    const swatch = element("i");
    swatch.style.background = statusColors[status];
    labelNode.append(swatch, document.createTextNode(label(status)));
    document.getElementById("map-legend").append(labelNode);
  }
}

/** Method copy is shared with the workbook rather than maintained twice. */
function renderMethod() {
  for (const item of data.method) {
    const block = element("section");
    block.append(element("h3", item[0]), element("p", item[1]));
    document.getElementById("method-content").append(block);
  }
}

/** Recompute visible rows only; header totals remain clearly labelled full-dataset totals. */
function renderViews() {
  const projects = visibleProjects();
  const deals = visibleDeals();
  renderTable("projects", projects);
  renderTable("deals", deals);
  renderMap(projects);
  const total = state.tab === "deals" ? data.summary.counts.deals : data.summary.counts.projects;
  const shown = state.tab === "deals" ? deals.length : projects.length;
  document.getElementById("result-count").textContent = "Showing " + shown + " of " + total + (state.tab === "deals" ? " transactions." : " projects.");
}

/** Tab changes preserve filters so the user can follow the same research question. */
function setTab(tab) {
  state.tab = tab;
  for (const button of document.querySelectorAll("[data-tab]")) {
    const active = button.dataset.tab === tab;
    button.classList.toggle("active", active);
    button.setAttribute("aria-selected", String(active));
    button.tabIndex = active ? 0 : -1;
    document.getElementById("panel-" + button.dataset.tab).hidden = !active;
  }
  document.getElementById("filter-area").hidden = tab === "method" || tab === "company";
  document.body.classList.toggle("company-view", tab === "company");
  document.getElementById("deal-type-label").hidden = tab !== "deals";
  document.getElementById("deal-status-label").hidden = tab !== "deals";
  document.getElementById("filter-note").textContent = tab === "deals" ?
    "On Deals, project filters use linked projects. Check each deal's date and status." :
    "Project filters apply together. A recent transaction is determined by the written date rule.";
  renderViews();
}

/** Search only literal registry names; search folding never changes the mapping. */
function matchingCompanies(query) {
  return data.companies.filter(function (company) {
    return searchText(company.canonical_name + " " + company.aliases).includes(searchText(query));
  }).sort(function (a, b) { return a.canonical_name.localeCompare(b.canonical_name); });
}

/** Hide every other company so browser printing includes only the chosen snapshot. */
function showCompany() {
  const selected = document.getElementById("company-picker").value;
  for (const brief of document.querySelectorAll("[data-company]")) {
    brief.hidden = brief.dataset.company !== selected;
  }
  document.getElementById("print-company").disabled = !selected;
}

/** Keep the choice when possible and show an explicit empty state on no matches. */
function populateCompanies() {
  const picker = document.getElementById("company-picker");
  const previous = picker.value;
  const matches = matchingCompanies(document.getElementById("company-search").value);
  picker.replaceChildren();
  for (const company of matches) {
    const option = element("option", company.canonical_name);
    option.value = company.company_id;
    picker.append(option);
  }
  if (matches.some(function (company) { return company.company_id === previous; })) picker.value = previous;
  else if (matches.length) picker.value = matches[0].company_id;
  else picker.value = "";
  picker.disabled = !matches.length;
  document.getElementById("company-empty").hidden = matches.length > 0;
  showCompany();
}

/** Open scope, older deals and sources for print, then restore the reading state. */
function attachCompanyControls() {
  populateCompanies();
  const initial = data.companies.find(function (company) { return company.canonical_name === "eStruxture"; });
  if (initial) document.getElementById("company-picker").value = initial.company_id;
  showCompany();
  document.getElementById("company-search").addEventListener("input", populateCompanies);
  document.getElementById("company-picker").addEventListener("change", showCompany);
  document.getElementById("print-company").addEventListener("click", function () { window.print(); });
  let openedForPrint = [];
  window.addEventListener("beforeprint", function () {
    openedForPrint = [];
    if (state.tab !== "company") return;
    for (const detail of document.querySelectorAll(".company-brief:not([hidden]) details")) {
      if (!detail.open) { detail.open = true; openedForPrint.push(detail); }
    }
  });
  window.addEventListener("afterprint", function () {
    for (const detail of openedForPrint) detail.open = false;
    openedForPrint = [];
  });
}

/** A reset returns the user to the complete dataset, without changing the CSVs. */
function clearFilters() {
  for (const input of document.querySelectorAll("#filter-area input")) {
    if (input.type === "checkbox") input.checked = false;
    else input.value = "";
  }
  for (const select of document.querySelectorAll("#filter-area select")) select.value = "";
}

/** Make map/deal links land on a visible, expanded project with all its evidence. */
function openProject(projectId) {
  clearFilters();
  state.expanded.add(projectId);
  setTab("projects");
  const row = document.getElementById("project-" + projectId);
  row.scrollIntoView({block: "start", behavior: "smooth"});
  row.querySelector("button").focus({preventScroll: true});
}

/** Keep mouse and keyboard tab behavior aligned. */
function attachTabs() {
  const buttons = Array.from(document.querySelectorAll("[data-tab]"));
  buttons.forEach(function (button, index) {
    button.addEventListener("click", function () { setTab(button.dataset.tab); });
    button.addEventListener("keydown", function (event) {
      let next = index;
      if (event.key === "ArrowRight") next = (index + 1) % buttons.length;
      else if (event.key === "ArrowLeft") next = (index + buttons.length - 1) % buttons.length;
      else return;
      event.preventDefault();
      setTab(buttons[next].dataset.tab);
      buttons[next].focus();
    });
  });
}

/** Connect controls once; rebuilding result rows does not duplicate handlers. */
function attachFilters() {
  for (const input of document.querySelectorAll("#filter-area input, #filter-area select")) {
    input.addEventListener(input.type === "search" ? "input" : "change", renderViews);
  }
  document.getElementById("reset-filters").addEventListener("click", function () { clearFilters(); renderViews(); });
  document.getElementById("reset-map").addEventListener("click", function () { clearFilters(); renderViews(); });
  for (const button of document.querySelectorAll("[data-sort]")) {
    button.addEventListener("click", function () {
      const sorting = state.sort[button.dataset.sortTable];
      sorting.direction = sorting.field === button.dataset.sort ? -sorting.direction : 1;
      sorting.field = button.dataset.sort;
      renderViews();
    });
  }
}

/** Start the ledger from inline data; only opening Map requests CDN libraries. */
function initialize() {
  renderHeader();
  addOptions("filter-province", data.summary.projects.by_province);
  addOptions("filter-project-status", data.summary.projects.by_status);
  addOptions("filter-backer-type", data.summary.projects.by_backer_type);
  addOptions("filter-use-case", data.summary.projects.by_use_case);
  addOptions("filter-tag", data.summary.tags);
  addOptions("filter-deal-type", data.summary.deals.by_type);
  addOptions("filter-deal-status", data.summary.deals.by_status);
  renderLegend();
  renderMethod();
  attachTabs();
  attachFilters();
  attachCompanyControls();
  setTab("company");
}

initialize();
