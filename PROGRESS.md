# M5 Company brief review — 2026-11-30; build/check passed, browser acceptance pending

## Review checklist (read in order)

1. [DEMO.md](DEMO.md), then open [site/index.html](site/index.html). Company brief
   is the first/default tab, with eStruxture selected. Follow its projects,
   backing evidence, recent deals, older history, gaps and dated sources.
2. [out/briefs/C001.md](out/briefs/C001.md): compare the eStruxture Markdown
   snapshot with the page. Expand D006's amount scope in the page and find the
   same complete note here. Review the source evidence appendix.
3. [data/companies.csv](data/companies.csv), then
   [scripts/companies.py](scripts/companies.py), [scripts/schema.py](scripts/schema.py)
   and [scripts/validate.py](scripts/validate.py). Trace the Hut 8 alias and the
   explicit routing exceptions; explain why unknown new parties fail.
4. [scripts/company_briefs.py](scripts/company_briefs.py), then
   [scripts/company_html.py](scripts/company_html.py). Follow one exact company
   match, a project-only deal association, a blank-field gap and a date group.
   Check that no company capacity/transaction-value totals are inferred.
5. [scripts/build_site.py](scripts/build_site.py), the
   [HTML](scripts/templates/site.html), [CSS](scripts/templates/site.css) and
   [JavaScript](scripts/templates/site.js) templates, then [Makefile](Makefile).
   Follow the searchable picker, print lifecycle and `make briefs` command.
6. [tests/test_company_briefs.py](tests/test_company_briefs.py),
   [tests/company_logic.cjs](tests/company_logic.cjs), then
   [tests/test_build.py](tests/test_build.py). Separate tested date/mapping/output
   behavior from unverified browser layout and print pagination.
7. [README.md](README.md), then the M5 sections of [DESIGN.md](DESIGN.md) and
   [LEARNING.md](LEARNING.md). Check P005's corrected note in
   [data/projects.csv](data/projects.csv) against its existing backer_types field.

## Quiz (answers in LEARNING.md)

1. Why can a deal appear in a brief without its linked facility appearing as
   the company's own project?
2. As of 2026-11-30, how should 2024-11-30, 2024-11 and a blank deal date be grouped?
3. Why can a new build still say Sources checked on 2026-11-16, and what does
   an investment gap mean?

## Hands-on task (15–20 minutes)

Double-click the site and confirm Company brief/eStruxture opens first. Read
CAL-3's MW type and scope, then compare its location precision with CAL-2.
Expand D006's amount note and Older deals; find D005. Expand the judgment caveats
and one source's field quotations. Search `Mining Corp.` and confirm Hut 8 is
selected; try an unmatched name and clear it. Return to eStruxture, open Print
company brief, and inspect the preview without printing: only eStruxture should
appear, including older deals and all scope notes. Cancel and confirm the prior
open/closed sections return. Compare [C001.md](out/briefs/C001.md), run
`make briefs` and `make check`, and record actual visual/keyboard/print outcomes.
Do not edit research facts for this exercise.

---

## Done and verified

- Added **23 companies / 24 exact aliases** from existing operator and party
  strings. Every populated developer_operator must map. Every deal party must
  map unless explicitly exempted as an existing financing/property/authority
  counterparty or asset string. Historical operating-side parties are included;
  unknown names, duplicate aliases and unsafe IDs fail validation.
- Company brief is the first/default tab, preselecting eStruxture. The header
  states the requested preparation job. A searchable native picker selects one
  snapshot independently of the ledger filters; empty searches have a visible
  no-match state and disable printing.
- Briefs include recorded projects with status, exact MW/type/phase, municipality
  and geographic precision; project-context backer/type sets with citations;
  recent deals with counterparties, exact amount/currency, scope notes and status;
  expandable older deals; actual blank key fields and complete notes labelled
  as gaps for human judgment; source URLs, evidence quotes and recorded dates.
- A shared Python snapshot drives HTML and Markdown. Exact operator membership
  is separate from deal-party/project-link association. The recent window uses
  each deal's announcement date, not the linked project's recent_transaction tag.
  Partial dates spanning the cutoff, future dates and blank dates stay separate
  from definitely older deals. Leap-day and both inclusive endpoints are tested.
- `make briefs` validates and writes **out/briefs/C001.md through C023.md**;
  `make build` includes these alongside the site, existing five-sheet workbook,
  dataset brief, summary and generated DEMO.md. Company CSV changes invalidate
  a stale summary just like changes to the research CSVs.
- Print styles and browser event handling show only the selected company and
  expand all its scope notes, older deals and evidence, then restore the prior
  expansion state. Long histories/evidence appendices can span multiple pages.
- Corrected only P005/Q01's stale note about its backer classification being
  blank. Its actual backer_types value and evidence are unchanged. Compared all
  original research cells: that notes cell is the sole difference. Deals and
  evidence retain their original SHA-256 hashes byte for byte. No research,
  source refresh, geocoding, new claims or dependencies were added.
- Updated README, DESIGN, LEARNING, this review block and the HANDOFF M5
  amendment. The generated two-minute demo now starts with eStruxture and covers
  backing, amount scope, the 24-month window, judgment gaps and dated sources.
- **`make build`, `make briefs` and `make check` passed. 166 tests passed**,
  including all three Node suites. Coverage includes mapping failures, gaps,
  direct versus linked deals, evidence/scopes, empty/alias company searches,
  print expansion/restoration, date boundaries and fresh-directory exports.
  Static HTML inspection found 23 briefs, only C001 initially visible, and all
  23 older-deal groups initially collapsed. Whitespace checks pass with the
  existing CSV CRLF line-ending convention recognized.
- No Git metadata writes, commits, pushes, publication, deployment or messages.

## Numbers (unchanged research snapshot)

| Measure | Result |
| --- | ---: |
| Companies / literal aliases | **23 / 24** |
| Generated company Markdown briefs | **23** |
| Projects / deals / evidence rows | **40 / 17 / 567** |
| Quotations marked verified | **567 / 567 = 100.00%** |
| Recorded source access/check snapshot date | **2026-11-16** |
| Build date / recent-window start | **2026-11-30 / 2024-11-30** |
| eStruxture projects / recent deals / older deals | **3 / 2 / 2** |
| Passing tests | **166** |

The recorded quotation statuses are inherited. This session did not fetch or
recheck research sources, certify their current accuracy or change factual cells.
Company routing does not claim a complete portfolio or capitalization table.

## Not done, blockers and limitations

- **Actual browser and print acceptance remain pending.** Browser inventory
  returned “The browser access host is unavailable.” Native Chrome access
  returned “Computer Use was not approved to use Google Chrome.” No browser
  rendering, screenshot, keyboard acceptance, viewport fit or print pagination
  is claimed. The new Node tests use DOM test doubles; earlier map acceptance
  also remains outstanding. There is no blocker to generating/validating M5.
- Company grouping uses only recorded names and existing links. It cannot
  establish undisclosed owners, current control or a comprehensive portfolio.
  Backer types are set-level values, not per-name assignments. Source dates
  reflect saved evidence, not new live checks. Owner review remains pending.

## Stop and next review

Stopped after M5 as requested. Next step is the review checklist and browser/
print exercise above. No subsequent milestone or research work has started.

---

# Archived map-polish review — 2026-11-18; build/check passed, browser acceptance pending

## Review checklist (read in order)

1. Open [site/index.html](site/index.html), select Map, and use the hands-on task
   below. Check neutral circles, readable counts, thin boundaries and the
   selected province highlight. Read the map credit and Method tab.
2. [scripts/templates/site.css](scripts/templates/site.css), then
   [scripts/templates/site.js](scripts/templates/site.js): follow `clusterIcon`,
   `provinceStyle`, `createMap` and `renderMap`. Explain circle size, CSS
   specificity, the non-interactive boundary pane and highlight reset.
3. [scripts/prepare_boundaries.py](scripts/prepare_boundaries.py), then
   [data/canada_provinces.geojson](data/canada_provinces.geojson). Inspect its
   source/licence URLs, source hash, access date and 13 province/territory codes.
4. [scripts/build_site.py](scripts/build_site.py), then
   [scripts/method.py](scripts/method.py). Trace boundary embedding and the
   shared source/licence text in the site and workbook Method sheet.
5. [tests/test_boundaries.py](tests/test_boundaries.py),
   [tests/test_build.py](tests/test_build.py), then
   [tests/map_logic.cjs](tests/map_logic.cjs). Distinguish checks on output and
   API calls from the browser acceptance that still needs to be performed.
6. The map-polish sections of [DESIGN.md](DESIGN.md) and
   [LEARNING.md](LEARNING.md), then [README.md](README.md). Read why the light
   public-domain basemap fits a double-clicked local file without tile services.

## Quiz (answers in LEARNING.md)

1. Why can a later-loaded stylesheet break count centring, and how is this prevented?
2. Why can the map geometry be simplified while project coordinates stay untouched?
3. Why use an embedded Natural Earth basemap instead of assuming a free tile URL is permitted?

## Hands-on task (15–20 minutes)

Double-click `site/index.html` with internet available and open Map. Check that
the initial clusters have centred, bold, unclipped counts at normal browser
zoom and at 125%. Click a cluster to zoom, then expand Montréal's coincident
points and open two different projects. Compare single-marker colours to the
status legend. Select QC, then AB: confirm only the chosen area gets the pale
fill, and that the outlines never steal marker clicks. Add a search that matches
nothing, then clear it; confirm the province highlight follows the filter even
when there are no results. Use Show all locations to clear the highlight and
restore all 40 projects. Read the Natural Earth source/licence in Method and
record actual passes or failures. Finish with `make check`; do not edit research
data for this exercise.

---

## Done and verified

- Custom cluster circles now use a single muted slate fill, white bold 13px
  counts and 34/40/48px size steps, with additional width for unusually long
  numbers. Explicit centre anchors, line height and a more specific CSS rule
  prevent the later Leaflet stylesheet from replacing grid centring. Default
  markercluster colour styling is not loaded. Single-project status colours
  and stored coordinates are unchanged.
- Downloaded Natural Earth v5.1.2 1:50m admin-1 once through the existing polite
  cached fetcher. Kept all **10 provinces and 3 territories**, reduced display
  coordinate precision, and stored **244,202 bytes** in
  `data/canada_provinces.geojson`. Source URL, SHA-256, access date and
  public-domain licence are included. `make build` embeds it without fetching.
- Thin light-grey outlines and neutral land/water fills form the light basemap.
  The layer sits below markers and cannot intercept clicks. A province filter
  lightly highlights that area; switching, clearing and zero-result combinations
  are covered by the JavaScript API-contract tests.
- The map credit, shared Method tab/workbook sheet, README and DESIGN cite the
  source/licence. Used the embedded Natural Earth basemap because CARTO now
  requires a key and OSM tiles require an HTTP Referer that a double-clicked
  file cannot supply. No tile requests or new browser/Python dependencies.
- **`make build` passed. `make check` passed: 138 tests**, including both Node
  suites. Added offline boundary/geometry checks and embedding/attribution
  assertions, and expanded cluster output and filter-highlight assertions.
  The existing clean-directory output test also passed with the local asset.
- SHA-256 comparisons confirm that `projects.csv`, `deals.csv`, `evidence.csv`,
  `geocode_cache.json` and the old `canada_outline.json` are **byte-for-byte
  unchanged**. Only the new display-boundary asset was added to `data/`.
  The build regenerated the usual outputs, with the current build date and
  updated Method text. No research or quotation re-check was performed.
- Updated learning notes, design decisions and this review block. No Git
  metadata writes, commits, pushes, publication, deployment or messages.

## Numbers (unchanged research snapshot)

| Measure | Result |
| --- | ---: |
| Projects / deals / evidence rows | **40 / 17 / 567** |
| Quotations marked verified | **567 / 567 = 100.00%** |
| Projects with coordinates | **40 / 40** |
| City/approximate / province precision | **38 / 2** |
| Boundary divisions / stored bytes | **13 / 244,202** |
| Passing tests | **138** |

Quotation status is inherited from the prior dated source checks; this session
did not refresh research sources or certify their current accuracy.

## Not done, blockers and limitations

- **Actual browser acceptance remains pending.** Browser inventory reported
  that the browser access host was unavailable; native Chrome access was not
  approved. No visual centring, live cluster/spiderfy interaction or screenshot
  is claimed. The automated checks use Leaflet test doubles.
- The light basemap is a simplified geographic reference with no street tiles
  or legal/site-boundary accuracy. Leaflet and markercluster still need CDN
  connectivity. Owner review and earlier outstanding browser checks remain.

## Stop and next review

Stopped after the requested map polish. Next step: the review checklist and
browser exercise above. No further research or milestone work has started.

---

# Archived M4 review — 2026-11-16; implementation and source QA complete, browser acceptance pending

## Review checklist (read in order)

1. [DEMO.md](DEMO.md), then [out/summary.json](out/summary.json). Trace the five
   demo figures to their JSON fields and note the separate recapitalization count.
2. [out/m4_qa.md](out/m4_qa.md), then [out/m4_audit.txt](out/m4_audit.txt).
   Review the ten randomly selected projects, ownership quotation improvements
   and P013's corrected coordinate note. This was Codex's review; owner review
   is still pending.
3. Open [site/index.html](site/index.html) by double-clicking it, with internet
   access for Map. Check Deals and both priority filters, then the numbered
   clusters and individual markers using the hands-on task below. Actual
   browser acceptance has not passed in this environment.
4. [data/deals.csv](data/deals.csv), D005; then E0224, E0574 and E0575 in
   [data/evidence.csv](data/evidence.csv). Read the two primary releases and
   the distinction between announcement date and final closing. Check the
   canonical eStruxture values in P021/P034 and D005–D008; quotes remain literal.
5. [scripts/schema.py](scripts/schema.py), [scripts/validate.py](scripts/validate.py),
   [scripts/summary.py](scripts/summary.py), then [scripts/templates/site.js](scripts/templates/site.js),
   [scripts/map_assets.py](scripts/map_assets.py) and [tests/map_logic.cjs](tests/map_logic.cjs).
   Follow alias validation, separate recap counts, CDN loading, marker grouping,
   bounds and the route from a project-list button to its popup.
6. Open [out/Canada_Data_Centre_Tracker.xlsx](out/Canada_Data_Centre_Tracker.xlsx)
   and [out/brief.md](out/brief.md). The Method sheet/tab share
   [scripts/method.py](scripts/method.py); My read remains empty.
7. [README.md](README.md), the M4 section of [DESIGN.md](DESIGN.md), then
   the M4 section of [LEARNING.md](LEARNING.md). Read
   [scripts/demo.py](scripts/demo.py) before editing the generated demo guide.

## Quiz (answers in LEARNING.md)

1. Why did D005's classification change without increasing the deal count?
2. Why do literal quotations still contain eStruxture Data Centers?
3. What does a cluster count mean, and what can the map tests not prove?

## Hands-on task (15–20 minutes)

Perform and record the pending browser acceptance check. Double-click the site;
confirm Deals opens first, then try both priority filters and expand a deal's
evidence. Clear filters, open Map with internet, and confirm all 40 markers are
included in the starting bounds. Click a Montréal cluster until coincident
markers fan out; select two different projects and compare their popup IDs.
Use MTL12 and P013 in the project list to open their individual markers; read MW
type and city/province precision. Follow a project link to its expanded evidence.
Apply a province filter, check that the clusters/list/count agree, then select
Show all locations. Try keyboard navigation. Record actual failures or passes;
do not assume the tests below establish browser behaviour. Finish by running
`make check`; do not edit research facts for this exercise.

---

## Done and verified

- **Clustered map implemented:** Leaflet 1.9.4 and Leaflet.markercluster 1.5.3
  load from pinned CDN URLs with integrity hashes. Numbered clusters zoom or
  spiderfy; every project has its own marker/popup and list-button route through
  `zoomToShowLayer`. Initial bounds include all markers; filters rebuild/refit
  the visible group. Stored coordinates do not move. Province points are hollow
  and precision remains beside locations and coordinates.
- CDN loading happens only when Map opens. Tables, evidence and the project
  list remain usable if it fails. README and Method disclose the internet
  requirement. The embedded Natural Earth outline remains; no street tiles,
  new geocoding requests, framework or Python dependency were added.
- **Canonical name:** project and deal values now consistently use `eStruxture`.
  P021/P034 and D005–D008 changed, along with evidence values E0181, E0220,
  E0228, E0238, E0251 and E0486. The [Fengate source](https://fengate.com/news/fengate-closes-record-1-8-billion-estruxture-data-center-deal)
  explicitly equates the long/short names. Quotes, URLs and publisher wording
  remain verbatim; the validator rejects the known alias in entity/evidence values.
- **D005 uses `recapitalization`.** Fengate's June release supports a stake
  increase and new capital, but acquisition was too broad a label for the whole
  transaction. The [October 16 primary adviser release](https://www.kirkland.com/news/press-release/2024/10/kirkland-advises-fengate-on-largest-data-center-transaction-in-canada)
  explicitly describes a recapitalization. Added the enum and updated evidence,
  schema/spec, validator tests and summaries. Counted once, separately from
  acquisitions and standalone equity/debt financings. June 19 stays the
  announcement date; the later source reports final closing in October. Both
  sources and their timing are explained in the deal note. No ID was retired
  or reused, and the total transaction count is unchanged.
- **Ten-project QA completed:** seed `20261116`, chosen before source review.
  Reviewed P014, P041, P027, P022, P034, P021, P001, P037, P013 and P023 against
  their 108 evidence rows and relevant source context. Corrected P013's stale
  note claiming blank coordinates. Strengthened ownership excerpts E0278,
  E0288, E0417 and E0421 using explicit acquisition wording. No numerical
  substitutions or unsupported classifications were needed. Findings and scope
  are recorded in `out/m4_qa.md`.
- Neutral charcoal/slate/grey styling now covers the site, custom clusters and
  workbook header. No third-party firm branding or borrowed palette.
- Finished shared Method text, README, DESIGN and M4 LEARNING/quiz answers.
  Added `scripts/demo.py` and generated DEMO.md with a two-minute click path
  and five figures from summary.json. `make build` regenerates the guide.
- Rebuilt site, summary, workbook and brief. The five brief observations still
  concern deal activity; all My read bullets remain empty.
- **Checks:** `make check` passed with **134 tests**, including both optional
  Node suites (filter/value logic and map API contracts). `make build` passed
  here and in a fresh directory without cache/prior output; summary, HTML and
  DEMO.md reproduced exactly. Production HTML records and workbook row counts
  match the CSVs. `make audit` printed ten distinct project blocks; the seeded
  QA sample is separately saved in `out/m4_audit.txt`.
- **Quotes:** `make sources` rechecked all rows, including the affected evidence.
  All 567 verify. A separate whitespace-only comparison preserved case and
  punctuation and found no word-for-word mismatch among any of the 567 quotes.
  Existing snapshots were reused; this was not a full live refresh.
- No Git metadata writes, commits, pushes, publication, deployment, email or posts.

## Numbers (CSV/summary snapshot, 2026-11-16)

| Measure | Result |
| --- | ---: |
| Projects | **40** |
| Linked transactions since 2022 | **17** |
| Acquisitions | **8** — 6 closed; 2 announced |
| Debt financings / equity raises | **6 / 1** |
| Recapitalizations / partnerships | **1 / 1** |
| Evidence rows | **567** |
| Verified quotations | **567 / 567 = 100.00%** |
| Rows in out/manual_check.md | **0** |
| Source URLs / distinct URL-quotation pairs | **53 / 255** |
| Random QA projects / their evidence rows | **10 / 108**, across 19 source URLs |
| Projects with marker coordinates | **40 / 40** |
| City/approximate / province precision | **38 / 2**; no site-precision claims |
| Unmapped projects | **0 — none** |

The five figures in DEMO.md are 40 projects, 17 transactions, 8 acquisitions,
7 debt/project financings and equity raises, and 100.00% quotation verification.
The financing measure excludes the separately classified recapitalization.
Verification measures text presence in dated snapshots, not fact certification,
current status or market coverage. MW types and transaction amounts are not combined.

## Not done, blockers and limitations

- **Browser acceptance remains unverified.** The prior Chrome startup attempt
  aborted during macOS application registration before loading the local file.
  No actual rendering, double-click acceptance, cluster/spiderfy interaction,
  keyboard/DOM acceptance or screenshot is claimed. Map tests use Leaflet test
  doubles; they establish API calls and data coverage, not real browser results.
  M4's implementation/source QA is complete; the earlier M3 browser criterion
  remains outstanding, so this is not a claim that all project acceptance passed.
- Map libraries require CDN connectivity. The list/table fallback works at the
  application-logic level; its actual browser interaction is part of the same
  pending acceptance check. The coarse outline has no street/site detail.
- The source QA is a ten-project sample plus targeted D005/name checks; it is
  not a comprehensive current-status or ownership review. Exact quotes still
  require judgment about scope and support. Owner review remains pending.
- Next unused IDs: **P042, D018, E0576**. P025 and earlier retired evidence IDs
  remain unused.

## Stop and next review

Stopped after the requested M4 work. No further milestone or publication work
has started. The next review is the checklist and browser exercise above.

---

Historical M3/M2/M1/M0 records follow. Their map design, stage descriptions and
counts are superseded by this M4 record.

# Archived M3 review — outputs built 2026-11-16; browser acceptance pending

## Review checklist (read in order)

1. [out/brief.md](out/brief.md), then [out/summary.json](out/summary.json).
   Trace the five deal observations to their computed counts and scopes.
2. Open [site/index.html](site/index.html) by double-clicking it. Follow
   [out/m3_checks.md](out/m3_checks.md), which distinguishes passed checks from
   the browser acceptance check that could not run here.
3. Open [out/Canada_Data_Centre_Tracker.xlsx](out/Canada_Data_Centre_Tracker.xlsx).
   Read Summary, Deals, Projects, Evidence and Method; inspect the MW type and
   geographic precision beside numeric values.
4. [data/deals.csv](data/deals.csv), D002 and D016, then their evidence in
   [data/evidence.csv](data/evidence.csv). Compare the two objects of acquisition
   and the different status wording in the shared Cologix release.
5. [scripts/summary.py](scripts/summary.py), [scripts/output_common.py](scripts/output_common.py),
   then [scripts/build_site.py](scripts/build_site.py) and its
   [HTML](scripts/templates/site.html), [CSS](scripts/templates/site.css) and
   [JavaScript](scripts/templates/site.js) templates. Follow one filter to its
   linked-project matching function and one evidence row into the page.
6. [scripts/export_xlsx.py](scripts/export_xlsx.py), [scripts/brief.py](scripts/brief.py),
   [scripts/audit.py](scripts/audit.py), then [tests/test_build.py](tests/test_build.py)
   and [tests/site_logic.cjs](tests/site_logic.cjs).
7. [README.md](README.md), [DESIGN.md](DESIGN.md), then the M3 section of
   [LEARNING.md](LEARNING.md).

## Quiz (answers in LEARNING.md)

1. Why keep D002 and D016, and why do their statuses differ?
2. Why can the recent-transaction project filter still show an older deal?
3. Why embed JSON in the HTML and reject a stale summary after a CSV edit?

## Hands-on task (15–20 minutes)

Complete the pending browser check. Open `site/index.html`, select the backed
filter, then both priority filters. With all other controls clear, expect
13 then 11 deals (12 then 5 projects in the Projects view). Expand D002/D016
and compare their evidence. Clear filters, switch to Map, and select P013 from
the list to inspect province precision. Follow P002 to its evidence and check
E0177's corrected address. Record any visual or interaction failure without
editing the research CSVs. This check is not claimed as passed yet.

---

## Implemented and verified

- **D002 and D016 are distinct transactions.** The [Cologix release](https://cologix.com/news/cologix-expands-investment-in-toronto-with-acquisition-of-cim-groups-interest-in-tor4-and-strategic-facility-acquisition-of-cim-groups-105-clegg-data-center/)
  separately describes buying CIM's partnership interests in TOR4 and buying
  the TOR5 facility. Its completed-ownership wording supports D002's closed
  status; its future-tense description of the concurrent TOR5 acquisition
  supports D016's announced status. Retained both IDs and expanded their notes.
  No deal was merged or retired. P003 continues to count the shared campus once;
  the previously retired project ID P025 remains retired.
- Implemented HANDOFF 5.6–5.10: computed summary, one-file HTML page, five-sheet
  Excel workbook, deal-focused brief and random evidence audit command.
- Deals is the default view. The backed/recent project filters are prominent;
  all selected project conditions must match the same linked project. Every
  record can expand to its full fields and all evidence. Sorting, text search,
  province/status/backer/use-case/tag filters and empty states are implemented.
- The page embeds an offline Natural Earth Canada outline, sourced project
  coordinates and all code/data. MW type and geographic precision accompany
  displayed values. Each project is assigned a marker; shared points retain
  their coordinates and open a list. No runtime map tiles or CDN are needed.
- Excel preserves numeric cells, blanks, source hyperlinks, filters and frozen
  headers. Its Method text matches the site's. Source text remains literal in
  both outputs. Exporters reject mismatched CSV/summary fingerprints.
- The brief's five observations cover acquisitions, financing disclosures,
  recent transaction activity, institutional classifications and named recorded
  backers. All figures come from summary.json. The three opinion bullets remain
  empty. No transaction amounts or different MW types are added together.
- `make build` passed in the workspace and in a fresh directory with only data,
  scripts/templates and Makefile, using installed requirements. The fresh build
  needed no cache, existing output, network fetch or Git metadata.
- Final `make check`: validation passed and **125 tests passed**, including
  **18 JavaScript logic assertions** via the optional existing Node executable.
  `make audit` printed **10 distinct projects** with all project evidence and
  linked-deal evidence. This was a command check, not M4's manual source QA.
- No factual values or quotations changed during M3; only the two deal notes
  were clarified. The retained source-check report still has 565 verified rows.
  No Git writes, commits, pushes, publication, deployment or messages.

## Numbers (computed from CSVs and summary.json on 2026-11-16)

| Measure | Result |
| --- | ---: |
| Projects | **40** |
| Provinces | **5** |
| Linked transactions since 2022 | **17**, linking to 16 distinct projects |
| Acquisitions | 9 — 7 closed; 2 announced |
| Financings / equity raises | 6 debt financings; 1 equity raise |
| Additional partnership | 1 land-development LOI; closing/funding not established |
| Evidence rows | **565** |
| Verified quotations | **565 / 565 = 100.00%**, normalized matches in dated snapshots |
| Rows in out/manual_check.md | **0** |
| Source URLs / distinct URL-quote pairs | 52 / 253 |
| Projects with coordinates | **40 / 40**; 38 city/approximate, 2 province |
| Unmapped projects | **0** |
| Projects with the backed tag | 12 |
| Projects with the recent-transaction tag | 6 |
| Transactions announced in the recent window | 9, linking to 6 distinct projects |
| Reported MW — it_load | 264, across 4 reporting projects |
| Reported MW — grid_power | 1270, across 2 reporting projects |
| Reported MW — unspecified | 3189.9, across 21 reporting projects |

MW sums mix phases and statuses even within a type; they are not operational
capacity. Exact quotation matches do not certify claims or their interpretation.
The recent-project filter and the count of recent individual deals answer
different questions. All source snapshots retain their access dates.

## Not done, blockers and limitations

- **Browser acceptance remains unverified.** Chrome aborted during application
  registration before it loaded the local file. No screenshot, visual layout
  check, DOM interaction test or double-click acceptance test completed. Passing
  Python and JavaScript logic checks do not establish those results. Therefore
  M3's implementation is built, but its full browser acceptance criterion is
  outstanding; this is not an unqualified milestone-completion claim.
- The map is a geographic reference view, without street-level navigation or
  surveyed site boundaries. Co-located project markers overlap intentionally.
- No comprehensive new source/current-status review was performed. D016's
  eventual closing still needs direct evidence before its status can change.
- **M4 has not started.** No demo script or claimed manual random-row source QA.
- No runtime dependency was added. The optional JavaScript logic check skips
  if Node is unavailable; the build itself needs only the listed Python packages.
- Next unused IDs remain **P042, D018, E0574**; retired IDs remain unused.

## Next step

Complete the browser acceptance checklist and review the M3 outputs. Begin M4
only on a new instruction. This run stops at M3 as requested.

---

Historical M2/M1/M0 records follow; their stage descriptions are superseded above.

# Archived M2 review — completed 2026-11-16; quotation audit completed 2026-11-16

## Review checklist (read in order)

1. [out/quote_audit.md](out/quote_audit.md), then E0177, E0201, E0572 and E0573
   in [data/evidence.csv](data/evidence.csv). Compare E0177 to page 16 of the
   linked PDF and the new city/province evidence to Cologix's MTL8 page.
2. [README.md](README.md), then [data/deals.csv](data/deals.csv). Start with
   D004, D006, D010, D015 and D017; read each transaction's scope and status notes.
3. [data/projects.csv](data/projects.csv), then [data/evidence.csv](data/evidence.csv).
   Review P003's combined campus, P026–P031's gross/facility power and ownership,
   P038's blank data-centre capacity, and P041's updated completion target.
4. [scripts/schema.py](scripts/schema.py), [scripts/tag.py](scripts/tag.py), then
   [scripts/validate.py](scripts/validate.py). Follow `developer_type` from its
   allowed values through required evidence to the two amended tags.
5. [out/geocode_review.md](out/geocode_review.md),
   [data/geocode_cache.json](data/geocode_cache.json),
   [scripts/geocode.py](scripts/geocode.py), and
   [scripts/geonames.py](scripts/geonames.py). Inspect the two province markers
   and the three project-map fallbacks, including their precision notes.
6. [out/manual_check.md](out/manual_check.md), then E0177 in the evidence CSV.
   There are no automatic exceptions; manually read the source and claim anyway.
7. [DESIGN.md](DESIGN.md), [LEARNING.md](LEARNING.md), then the tests for
   [tags](tests/test_tag.py), [validation](tests/test_validate.py),
   [geocoding](tests/test_geocode.py) and [source extraction](tests/test_check_sources.py).

## Quiz (answers in LEARNING.md)

1. How can a dataset with 100% verified quotations still mislead when comparing transaction values?
2. What must change when a developer's classification changes from telco to hyperscaler while its backer type is blank?
3. Why store precision separately, and why not reuse one project-map point for all projects in that city?

## Hands-on task (15–20 minutes)

Add one synthetic test to `tests/test_tag.py`: a project with
`developer_type = hyperscaler` and `backer_types = pension`. Predict and assert
the sorted tags, then clear the backer field and assert the new result.
Use the existing `generate_tags` and `AS_OF` pattern. Run
`.venv/bin/python -m pytest tests/test_tag.py -q`, then `make check`.
Keep this exercise in test fixtures; do not invent research data.

---

## Done

- **Quotation correction and audit:** E0177 now reads `Cologix - MTL8 7350 rue
  Frederick-Banting Montréal QC Canada H4S 0B9`, matching page 16 of the PDF.
  The committed M1 quotation's `H4S 2A1` was a transcription error. M2 had
  shortened the quote to omit the postal code; this follow-up includes it
  correctly. The cached PDF was re-extracted and its page visually checked.
- Added E0572/E0573 from Cologix's own MTL8 facility page as the preferred
  primary evidence for city and province. Added the accurate `company_page`
  source type; its publication date remains blank. Removed P002's obsolete
  note saying the PDF still needed manual extraction.
- **Audit result:** the saved M1 report has exactly one unreadable quotation,
  E0177. All other 171 M1 quotations match word for word. A broader check of
  all 563 pre-correction M2 quotations found one additional mismatch: E0201
  used `Interest`, but the source says `interest`. Corrected that capitalization.
  After adding the two company-page rows, all **565/565** quotations match with
  whitespace collapsed and case/punctuation preserved. No other discrepancy
  or unreadable current source remains. See [out/quote_audit.md](out/quote_audit.md)
  for the scope, before/after findings and limitations of retained history.
- Completed M2 in the requested order: linked transactions, existing ownership
  and classifications, then additional projects with a sourced capacity, backer
  or transaction. All original P001–P020 are retained; P010–P012 now link to
  their shared portfolio acquisition. Eighteen of the original 20 have a sourced
  owner/backer; uncertain relationships remain blank.
- Added `developer_type` using the same vocabulary as `backer_types`, required
  its evidence, and updated both `hyperscaler_linked` and
  `pe_infra_pension_backed`. Updated schema, validator, tests and HANDOFF/DESIGN.
- Counted TOR4/TOR5 as one campus in P003, with two distinct linked acquisitions.
  Temporary P025 was merged and retired, not reused. Evidence preserves the
  earlier TOR4 capacity claim alongside the latest combined-campus figure.
- Geocoded every project. Nominatim made 25 unique cached API requests using
  the project User-Agent and two-second spacing. Two results were re-evaluated
  from saved bytes after municipality-selection fixes. Three final fallbacks
  use the projects' official maps. No guessed coordinates or site precision.
- Added `cryptography` as requested. Re-extracted E0177's public AES-encrypted
  PDF, corrected its quotation and update date, and verified it automatically.
- Final `make sources`: all 565 evidence rows exactly verified.
- Final `make check`: validation passed and **114 offline tests passed**.
  Tests include developer classifications/evidence, province markers, ambiguous
  locations, cached API policy migration, refusal/budget handling, offline dump
  matching, project-specific fallbacks and public AES-PDF extraction.
- Updated the review block, learning notes, design decisions and README.
  No Git metadata writes, commits, pushes, publication, deployment or messages.

## Numbers (computed from CSVs and reports on 2026-11-16)

| Measure | Result |
| --- | ---: |
| Projects | **40** |
| Provinces | 5 — AB 11; BC 9; ON 6; QC 13; SK 1 |
| Deals since 2022, all linked | **17** |
| Priority transaction types | **16** — 9 acquisitions; 6 debt financings; 1 equity raise |
| Additional partnership | 1 land-development LOI; closing/funding not established |
| Deals by announcement year | 2022: 1; 2023: 4; 2024: 5; 2025: 4; 2026: 3 |
| Evidence rows | **565** |
| Exactly verified evidence | **565 / 565 = 100.00%** |
| Fuzzy / not found / unreachable / unchecked | 0 / 0 / 0 / 0 |
| Rows in `out/manual_check.md` | **0** |
| Distinct source URLs | 52 |
| Distinct URL/quotation pairs | 253; all exactly matched |
| Projects with coordinates | **40 / 40** |
| Coordinate precision | 38 city/approximate reference; 2 province; 0 site |
| Nominatim request snapshots | 25 |
| Project-source map fallback entries | 3 — P017, P038, P039 |
| Unmapped projects | **0 — none** |
| Projects with reported MW | 27 |
| Projects with sourced owners/backers | 35 |
| Projects with sourced backer types | 20 |
| Projects with sourced developer types | 29 |
| Projects with disclosed investment amount/currency | 3; scopes differ |
| Deals with disclosed amount/currency | 9; scopes differ |
| Project statuses | 18 operational; 5 under construction; 6 announced; 11 blank |

Verification counts evidence rows, so a quotation reused for several fields
counts several times. This is exact text presence in dated fetched snapshots,
not independent certification of business facts, current status or comparability.
The follow-up audit also confirms all 565 quotes match with only whitespace
collapsed. The targeted PDF review is complete; broader human review of claim
interpretation remains pending. Source snapshots were fetched on 2026-11-16.

## Not done, limitations and blockers

- **M3 has not started.** No website, Excel workbook, summary/brief builders or
  audit command were implemented. The 40 markers are ready in the data; no
  rendered map exists yet. `make build` and `make audit` remain M3 targets.
- **No blocker remains for M2.** GeoNames' download host disallowed access in
  robots.txt, so the real Canada dump was not downloaded or used. Its offline
  reader is tested with fixtures. Official project maps resolved the remaining
  cases, with the failure and source provenance preserved in the cache.
- P013 and P014 have province-level markers. P017, P038 and P039 have approximate
  project-map points at city precision. These are not surveyed locations.
  M3 must show precision and attribution and retain a marker per project.
- Eleven developer classifications, twenty backer classifications, thirteen
  project capacities and eleven statuses remain blank. No typical values or
  inferred ownership percentages were inserted. This is a researched sample,
  not an exhaustive Canadian inventory.
- Platform transaction links are representative operator associations, not
  project-level allocations of proceeds. Backers can be parents, equity funds
  or lenders; read the role notes. Loan ceilings, accordions, property prices
  and portfolio recapitalizations are not interchangeable amounts.
- Deal status reflects what the captured source establishes. Some announced
  transactions need a later closing source; elapsed time alone is not evidence.
- Next unused IDs: **P042, D018, E0574**. P025 and removed evidence IDs remain
  retired. Do not renumber records to remove gaps.

## Next step

Review M2 using the block above. Begin M3 only after a new instruction.
This follow-up corrected and audited M2 evidence; no M3 work was started.

---

Historical M1/M0 records follow. Their counts, dependency decisions and geocoding
limitations describe earlier snapshots and are superseded by the M2 record above.

# Archived M1 review — completed 2026-11-16

## Review checklist (read in order)

1. [README.md](README.md) — what works now, commands, and limitations.
2. [data/projects.csv](data/projects.csv), then [data/evidence.csv](data/evidence.csv)
   — start with P001 (CAL-3), P005 (Q01), and P017 (Sherwood); read the phase notes.
3. [out/manual_check.md](out/manual_check.md) — the one quote needing manual review.
4. [out/geocode_review.md](out/geocode_review.md), then
   [data/geocode_cache.json](data/geocode_cache.json) — why every coordinate is blank.
5. [scripts/fetch.py](scripts/fetch.py), [scripts/check_sources.py](scripts/check_sources.py),
   then [scripts/geocode.py](scripts/geocode.py) — access, matching, and location checks.
6. [tests/test_fetch.py](tests/test_fetch.py), [tests/test_check_sources.py](tests/test_check_sources.py),
   and [tests/test_geocode.py](tests/test_geocode.py) — failures tested without network access.
7. [DESIGN.md](DESIGN.md), then [LEARNING.md](LEARNING.md) — choices, concepts, and quiz answers.
   The archived M0 checklist below covers the schema, validator, and tags.

## Quiz (answers in LEARNING.md)

1. Why can an exactly verified MW quotation still be unsuitable for comparing two projects?
2. Why are the individual TELUS cluster and Telehouse site capacities blank?
3. Which quote-check statuses go to manual review, and why include fuzzy?

## Hands-on task (15–20 minutes)

Do a small evidence audit. Find P001's capacity and type evidence, open the
government source, and explain which quantity the recorded number describes.
Then open E0177's linked PDF from `out/manual_check.md`, search for `MTL8`, and
check the address, province, and quoted wording. Record what you could or could
not verify in your own notes; leave generated `check_status` unchanged. Finish
by running `make check`.

---

## Done

- Read AGENTS.md and HANDOFF.md fully, after checking for PROGRESS.md.
- **M0:** created the virtual environment, six listed dependencies, Makefile,
  shared schema, CSV helpers, validator, all six tagging rules, empty CSVs, and
  documentation. `make check` passed on empty data and 80 offline test cases.
- **M1:** recorded 20 Canadian project/campus/region rows with field-level
  evidence; generated tags; ran source checks and geocoding; documented scope
  decisions, exceptions, learning material, and review tasks.
- Latest `make check`: validation passes and **94 tests pass**, including
  source extraction/matching, robots and redirect handling, cache reuse, request
  spacing, and geocoding rejection cases. No network calls in tests.
- M1's threshold is met: at least 20 projects across at least four provinces,
  every populated evidence-required field covered, and at least 90% of evidence
  verified or fuzzy. Stopped after M1 as requested.
- No Git metadata writes, commits, pushes, publication, deployment, or messages.

## Numbers (computed from CSVs and reports on 2026-11-16)

| Measure | Result |
| --- | ---: |
| Projects | 20 |
| Named provinces | 5 |
| Projects by province | AB 4; BC 5; ON 4; QC 5; SK 1 |
| Projects with province blank | 1 (P020 / VAN3) |
| Deals | 0 — M2 work |
| Evidence rows | 172 |
| Exactly verified evidence rows | 171 / 172 = 99.42% |
| Fuzzy rows | 0 |
| Unreachable/unextractable rows | 1 |
| Verified or fuzzy | 99.42% |
| Rows in `out/manual_check.md` | 1 — E0177 |
| Distinct source URLs | 21 |
| Distinct URL/quotation pairs | 86; 85 exactly matched (98.84%) |
| Projects with reported MW | 9 |
| Projects with disclosed investment amount and currency | 2 — both financing amounts |
| Statuses | 11 operational; 4 under construction; 5 blank |
| Projects with coordinates | 0 / 20 |
| Cached municipality queries | 13; all unresolved |

Verification percentages count evidence rows; the same quotation can support
several fields. Exact matching establishes text presence, not truth, current
status, or comparable MW scope. Source fetch dates are preserved in
`out/source_checks.json`; this session's sources were fetched on 2026-11-16.

## Not done and limitations

- **Geocoding is unresolved.** Nominatim's robots.txt disallows `/search`.
  AGENTS.md requires respecting it, so no search request was sent. Seventeen
  projects have blocked lookups; three lack a municipality/province pair
  (P013, P014, P020). All coordinates remain blank; nothing was guessed.
- **One manual quotation check:** E0177, MTL8's province. The public building
  regulator PDF was fetched, but pypdf requires the unlisted `cryptography`
  package to extract its encrypted text. Its indexed extract supports the
  location; the exact PDF quote remains unverified. No dependency was added.
- Unknown owners, classifications, capacities, currencies, dates, and statuses
  remain blank. Development partners are not automatically treated as owners.
  Multi-site, tenant, phase, financing, and economic-impact figures are kept
  distinct. The selected sources are not an exhaustive current-status review.
- Owner review of code and data is pending. No claim of completed human review.
- **M2–M4 not started:** no deal research rows, site, workbook, summary, brief,
  audit command implementation, build tests, or demo script. `make build` and
  `make audit` are reserved targets and are not usable yet.

## Blockers

- The requested geocoding route is blocked by its robots policy. Before a future
  map can show markers, this needs a permitted location source or an explicit
  change to the project's access method. Existing prohibitions were not bypassed.
- E0177 requires manual PDF review; it does not prevent the M1 verification
  threshold or structural checks from passing.

## Next step

Review the checklist and exercise above. M2 is the next milestone, only when
requested. Do not silently start it. Retain stable IDs: next project P021, next
evidence E0178; gaps reflect removed claims and must not be reused.

---

# Archived M0 review — completed 2026-11-16

## Review checklist (read in order)
1. `README.md` — setup, scope, and current limitations.
2. `scripts/schema.py` and the CSV headers in `data/` — the contract (files were empty at M0).
3. `scripts/common.py`, `scripts/tag.py`, then `scripts/validate.py` — data handling and checks.
4. `tests/conftest.py`, `tests/test_validate.py`, `tests/test_tag.py` — deliberate failures.
5. `DESIGN.md`, then `LEARNING.md` — decisions, concepts, and quiz answers.

## Quiz (answers in LEARNING.md)
1. Why is matching evidence by record and field alone insufficient?
2. Why keep an unknown capacity blank rather than set it to zero?
3. Why can a partial transaction date fail to trigger `recent_transaction`?

## Hands-on task (15 minutes)
Run `make check`. Read the `99.999` and `100` capacity tests in `tests/test_tag.py`.
Predict what `100.01` should do, add a test case for it, and rerun the check.
Explain which written rule produced the result.

---

M0 ended with 0 projects, 0 deals, 0 evidence rows, verification not applicable,
and all 80 tests passing. M1 then proceeded under the user's explicit instruction.
