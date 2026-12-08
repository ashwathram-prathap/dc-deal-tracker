# Design decisions

## M5 — company briefs from existing records

- **Exact registry, no new research.** `companies.csv` adds 23 stable IDs and
  24 literal aliases from current developer/operator and deal-party strings.
  The canonical name is also in its alias list. Hut 8 / Hut 8 Mining Corp.
  uses the identity already explicit in D015's summary. No other names are
  merged; KDDI / Telehouse and O’Leary Ventures / O’Leary Digital stay separate.
  Rejected fuzzy matching and inferred corporate-family rollups. Aliases are
  routing metadata, so no evidence rows were added or rewritten.
- **Fail closed on missing mappings.** Every populated developer/operator must
  map; every deal party must map unless in a small explicit routing-exception
  set in `scripts/companies.py`. Exceptions are existing lender/investor,
  property/authority or asset strings: La Caisse (D001), CIM Group (D002/D016),
  DataHiveOne (D003's identified facility), CDPQ (D004), Fengate Asset Management
  (D005), the D008 bank syndicate, Infrastructure at Goldman Sachs Alternatives
  (D009), the D010 lenders, Allied Properties REIT (D012), and Greenview Industrial
  Gateway (D017). Scotiabank appears in two deals. These exceptions do not add a
  researched entity classification. Historical/other operating-side parties
  such as Aligned, Cyxtera and TeraGo map even without current operator projects.
  Unknown new names fail rather than silently disappear. The validator also
  rejects duplicate aliases, unknown aliases, blank/unrecorded canonical names
  and malformed IDs. Rejected checking only names that already happen to map,
  which could never catch an omitted operator.
- **Association is not ownership.** A company gets only projects whose operator
  alias maps to its ID. Its deals match either a named party or an explicit
  project link. A link-only deal says so, and displays all its named parties;
  a direct match excludes only the selected company's aliases when listing
  other parties. The same deal is emitted once. Acquired historical operators
  do not inherit the buyer's projects. No project links or ownership facts change.
- **One model for two formats.** `company_briefs.py` builds the company snapshot;
  `company_html.py` renders escaped HTML and the Markdown renderer writes the
  same rows, caveats and evidence. Python performs date grouping once. The
  page's JavaScript only searches/selects briefs and handles printing. Rejected
  separate JavaScript aggregation, which could drift from the Markdown exports.
  The generated page embeds all briefs, with the company registry in its JSON;
  it opens locally without fetching files. All four CSVs are fingerprinted.
  `make briefs` validates and rebuilds the summary before writing company files.
  No dependencies were added. The workbook keeps its existing five sheets.
- **Scope travels with numbers.** Projects retain raw MW digits, MW type, phase
  notes, status and city/province precision. Backers group only identical name
  and type sets, with project IDs and citations; types are not zipped to names.
  Amounts keep raw digits and currency. Each deal has an expandable full scope
  note, and all notes also appear under the judgment gaps. No amounts or company
  capacities are totalled. Missing values are displayed as unreported, not zero.
- **Calendar window, not project tags.** Reuse `tag.is_recent` and its inclusive
  24-calendar-month cutoff, including February 29 clamping. A partial date is
  recent only when its full range is within the window. It is older only when
  its latest possible day precedes the cutoff. Boundary-straddling, future and
  missing dates stay separate. Rejected fixed 730-day windows and treating every
  non-recent date as older. The build as-of date fixes the view until rebuilt.
- **Gaps and source dates.** Check capacity, status, owners/backers, backer types,
  investment and expected_online per project; also expose missing deal dates,
  status, amount and parties. Copy every notes value, including older-deal notes.
  These are dataset gaps for human judgment, not claims that sources everywhere
  are silent. The source section preserves all field evidence and conflicting
  claims. “Sources checked on” uses saved verified/fuzzy rows' access dates and
  explicitly labels that provenance; it never substitutes today's build date.
  M5 neither fetched research nor refreshed quotation checks.
- **Local prep workflow.** Company brief is the first/default tab, with eStruxture
  selected. A labelled search narrows a native select using name/alias text;
  zero matches hide the previous brief and disable printing. The brief is a
  single view with a compact two-column layout and expandable long notes/history.
  Existing ledger filters are hidden and do not narrow the company snapshot.
  Print opens all details for the selected company and restores their previous
  state afterwards. Long evidence appendices can span pages; no arbitrary
  truncation is used to promise a one-page report.
- **Verification.** Offline Python checks cover registry failures, company/deal
  membership, gaps, scopes, exact strings, dated sources, clean-directory builds,
  stale company inputs and date edges. Node checks cover picker/search/empty
  state and print expansion/restoration alongside the existing suites. They do
  not prove visual layout. Browser inventory reported an unavailable host;
  native Chrome access returned “Computer Use was not approved to use Google
  Chrome.” Actual browser/print acceptance remains pending.


## Map polish — 2026-11-18

- **Neutral circles with readable counts.** Custom cluster icons use one muted
  slate colour (`#56616e`) and white, bold 13px counts. Diameters are 34px for
  2–9 projects, 40px for 10–99 and 48px for 100+, with extra room if more digits
  require it. Counts are never abbreviated. An explicit centre anchor and
  `border-box` keep the visual circle aligned with its map position. The
  `.leaflet-marker-icon.project-cluster` selector has enough specificity to
  preserve grid centring after Leaflet's CSS loads. The count has a one-line
  height and no inherited margin. Rejected the plugin's default colour classes
  and equal-size bubbles. Individual markers keep all existing status colours.
- **Embedded admin-1 geometry.** Use [Natural Earth 1:50m states and provinces,
  version 5.1.2](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_50m_admin_1_states_provinces.geojson)
  under its [public-domain terms](https://www.naturalearthdata.com/about/terms-of-use/),
  which allow personal, educational and commercial use and modification.
  `scripts/prepare_boundaries.py` uses the existing robots-aware, rate-limited
  fetcher and cache. The pinned source was downloaded once; the script also
  reuses that snapshot on subsequent runs. `data/canada_provinces.geojson`
  retains the source URL, access date, source SHA-256 and licence URL. Normal
  builds only read this local asset and embed its complete GeoJSON in the HTML.
  The old country-outline file is retained unchanged but no longer embedded.
- **Simple cartographic reduction.** The source already generalizes geography
  at 1:50m scale. Keep only Canada's 10 provinces and 3 territories and their
  name/postal-code properties, reduce coordinates to three decimal places,
  and remove consecutive duplicate vertices. Both sides of a shared border
  use the same grid; polygon parts and holes are preserved. Retain original
  coordinates for any tiny ring that would collapse. The result is **244,202
  bytes**, below the 300,000-byte budget. This is coordinate-precision
  reduction, not surveyed accuracy or a distance-bounded simplification.
  Rejected adding a GIS dependency or separately simplifying neighbouring
  curved borders, which can introduce mismatched edges. Research coordinates
  and all CSV numbers are untouched.
- **Quiet geography beneath markers.** The light land fill is `#fafbfc`, water
  `#eef0f2`, and province/territory outlines `#c5c9ce` at 0.8px. A dedicated pane
  at z-index 350 sits below Leaflet's markers (600). Both the layer and pane
  reject pointer interaction. Selecting a province changes only its fill to
  `#dfe5eb`; changing or clearing the filter updates the same layer. Highlight
  follows the selected filter even if another filter leaves zero projects.
  It never infers geography from marker counts or changes research values.
- **Public-domain light basemap for the double-click file.** The embedded
  Natural Earth geometry supplies the muted basemap with no street tiles.
  [CARTO's current offer](https://carto.com/basemaps/) and
  [machine-readable plan](https://dashboard.basemaps.carto.com/v1/plans)
  require an API key; no key was requested or account created.
  [OpenStreetMap's tile policy](https://operations.osmfoundation.org/policies/tiles/)
  requires a valid HTTP Referer from web pages. A `file://` page cannot supply
  that, so OSM's tile service is unsuitable for this delivery format. Rejected
  unkeyed CARTO URLs and OSM tile calls from the local file. Existing OSM
  geocoding attribution remains. The map credit and shared Method tab/sheet
  cite Natural Earth and its licence. CDN access for Leaflet remains required.
- **Verification and scope.** Offline tests cover all 13 divisions, size budget,
  closed rings, precision reduction, boundary embedding and attribution, exact
  cluster icon output at size thresholds and large counts, status colours,
  pane ordering and highlight reset/switch/empty-result behaviour. Research
  CSVs and geocoding cache were checked against pre-edit SHA-256 hashes.
  Browser preview could not run: the browser host was unavailable and native
  Chrome access was not approved. API-contract tests do not prove rendering
  or real cluster interaction. No dependency, research change, publication or
  subsequent milestone work is included.

This follow-up supersedes M4's country-outline layer and fixed cluster size.

## M4 — source QA, names and clustered map

- **Source-led transaction type.** The [June Fengate release](https://fengate.com/news/fengate-closes-record-1-8-billion-estruxture-data-center-deal)
  describes increased equity ownership and new capital. The [October primary
  adviser release](https://www.kirkland.com/news/press-release/2024/10/kirkland-advises-fengate-on-largest-data-center-transaction-in-canada)
  explicitly identifies a recapitalization. D005 now uses `recapitalization`
  rather than the broader acquisition label. It counts once, separately from
  acquisition and debt/equity-raise counts. The June announcement date remains;
  the note and additional evidence distinguish October final closing. Rejected
  creating a second deal or treating the whole amount as new site investment.
- **One approved name alias.** Fengate explicitly identifies eStruxture Data
  Centers as eStruxture. Use `eStruxture` in project/deal entity fields and
  evidence values, while retaining literal quotes, URLs and publisher labels.
  `NAME_ALIASES` and `check_canonical_names` prevent the known split recurring.
  No automatic fuzzy entity resolution: similar names can be different legal
  entities. Re-checking the six affected evidence values preserved every quote.
- **Clustered map at the user's request.** Replace the M3 SVG map with
  [Leaflet 1.9.4](https://leafletjs.com/reference-1.9.4.html) and
  [Leaflet.markercluster 1.5.3](https://github.com/Leaflet/Leaflet.markercluster/tree/v1.5.3).
  Each project gets its own marker, including shared coordinates. Clusters show
  counts, zoom on click and spiderfy coincident points; `zoomToShowLayer` makes
  the project list an individual route to every popup. Initial bounds include
  every marker; filters rebuild the group and refit the visible set. Explicit
  `maxZoom` supports clustering without a tile layer. Spiderfying is a temporary
  display layout; CSV coordinates and their precision remain unchanged.
- **Pinned, optional-to-the-ledger CDN loading.** `scripts/map_assets.py` records
  four unpkg URLs and SHA-384 hashes computed from fetched bytes. Leaflet CSS,
  markercluster base CSS, Leaflet JS and then the plugin load only on Map access.
  Integrity checking rejects changed bytes. The project fetcher could not read
  jsDelivr's robots policy (HTTP 400); unpkg succeeded under the normal fetch
  policy, and those bytes were cached. A visible failure message and project
  list remain usable when CDN loading fails. Rejected blocking all tables on
  external scripts. Python requirements remain unchanged; these are the
  explicitly requested browser dependencies, not an npm/build pipeline.
- **Geography and connectivity tradeoff.** Retain the embedded Natural Earth
  outline as a Leaflet GeoJSON layer. It is geographic context, not street
  navigation or site boundaries. No OSM tile service or tile cache is used.
  The map now needs internet for its CDN libraries; tables/evidence stay inline
  and usable offline. This deliberately supersedes M3's entirely offline map.
  README, the map status text and shared Method disclose the requirement.
- **Neutral presentation.** Use charcoal, slate, grey and white for the page,
  workbook and custom cluster icons. Muted status colours have text labels.
  The plugin's colourful default cluster stylesheet is unnecessary with our
  custom count icon. No third-party firm branding, logo or borrowed palette.
  Deals remains the default tab and both priority filters remain prominent.
- **Review different things separately.** The random sample uses a saved seed
  chosen before review, not ten convenient rows. `out/m4_qa.md` records source
  context and fixes for ten projects; `out/m4_audit.txt` saves their evidence.
  Cached-text checks additionally preserve case and punctuation. API-contract
  tests verify marker counts, bounds, plugin options, individual selection,
  filtering and CDN failure, using test doubles. They do not prove browser
  rendering or actual Leaflet animation. The prior Chrome startup failure
  leaves browser acceptance pending; it is never represented as a passing test.
- **Keep demo numbers reproducible.** `scripts/demo.py` reads the same validated
  summary as the other outputs. `make build` regenerates DEMO.md, including its
  five figures, so a classification change cannot leave old acquisition counts
  in the demo. Rejected manually duplicating totals. The brief still leaves
  every My read bullet empty for the owner.

Earlier sections preserve decisions at their original milestone. M4 supersedes
M3's SVG/no-runtime-network map and the earlier classification of D005.

## M3 — outputs and transaction review

- **Two distinct acquisitions.** The [2025-09-18 Cologix release](https://cologix.com/news/cologix-expands-investment-in-toronto-with-acquisition-of-cim-groups-interest-in-tor4-and-strategic-facility-acquisition-of-cim-groups-105-clegg-data-center/)
  distinguishes CIM's TOR4 partnership interests from the concurrent TOR5
  facility purchase. Completed-ownership wording supports D002's closed status;
  future-tense wording supports D016's announced status. Matching parties, date
  and campus do not make them duplicates. Both IDs remain; notes explain why.
- **One aggregate snapshot.** `summary.py` supplies every published aggregate
  and the five brief observations. Raw records retain their CSV values; live
  filter counts are computed from those embedded rows. SHA-256 fingerprints
  prevent exporters from mixing an old summary with edited CSVs. They establish
  consistency, not truth. Rejected separate calculations in each output.
- **Exact, qualified totals.** `Decimal` adds reported MW within each type;
  JSON stores the decimal result as a string. No combined MW total or sum of
  transaction values is produced. A typed sum still mixes phases and statuses
  and does not measure operating capacity. Excel uses numeric cells with type
  and currency formats. Blanks remain blank; page placeholders never mean zero.
- **Offline map.** Leaflet was allowed, not required. A vanilla SVG map embeds
  [Natural Earth's Canada geometry](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson),
  available under its [public-domain terms](https://www.naturalearthdata.com/about/terms-of-use/).
  `data/canada_outline.json` retains source coordinates, URL, license and access
  date. A simple equirectangular projection is easy to explain. This trades
  street-level navigation for a standalone offline file. The [OSM tile policy](https://operations.osmfoundation.org/policies/tiles/)
  expects a web Referer and prohibits offline tile downloads; no tiles were
  downloaded or embedded. OpenStreetMap location attribution remains visible.
- **No invented marker offsets.** Each project gets a circle at its retained
  coordinates. Shared points overlap and open all matching projects; a project
  list and keyboard controls make each reachable. Province points are hollow
  and labelled. Rejected moving points to make shared-city markers look separate.
- **Deals first; tags remain project rules.** The two priority filters stay
  visible above the default Deals tab. All selected project constraints must
  match the same linked project. A recent-transaction project can have older
  linked deals; their dates remain visible. Rejected silently turning the
  project tag into a deal-date filter. Amount sorting groups currencies.
- **Plain templates, one delivered file.** Editable HTML/CSS/JS live under
  `scripts/templates/`; the builder inlines them with JSON and map geometry.
  No server, browser fetch, JavaScript build tool or runtime network call is
  needed. JSON tag delimiters are escaped; source strings enter the DOM through
  `textContent`. Excel strings are explicitly text to prevent accidental formulas.
  The Method tab and sheet share `scripts/method.py`.
- **Brief and audit.** Five computed observations describe acquisition statuses,
  financing disclosure, recent activity, institutional classifications and named
  backer associations. They do not infer legal title or fill the author's three
  opinion bullets. `make audit` samples without replacement and includes every
  project quote plus linked-deal evidence; `--seed` makes a sample repeatable.
- **Checks and limits.** Offline pytest covers the output contract and command
  chain. An optional test runs the vanilla-JS logic with an existing Node binary;
  it installs no npm packages, skips if Node is absent, and is not a build or
  runtime dependency. A fresh-directory production build passed without caches
  or prior outputs. Chrome aborted before opening the page, so visual/DOM and
  double-click acceptance remain unverified. See `out/m3_checks.md`.

The entries below retain earlier milestone decisions. M3 supersedes their
statements that output builders are not yet implemented.

## M2 — current amendments

The user's M2 instructions supersede the historical M0/M1 dependency and
geocoding decisions below. M2 stops at the dataset and pipeline; outputs remain M3.

- **Quotation correction and source classification.** The follow-up audit restores
  E0177's full PDF address, including the correct `H4S 0B9`. The committed M1
  quotation had `H4S 2A1`; shortening the quotation in M2 did not make that
  original transcription correct. The PDF is supplementary location evidence;
  [Cologix's MTL8 facility page](https://cologix.com/data-centers/montreal/mtl8/)
  now supplies the preferred city/province evidence. Add `company_page` to the
  shared source-type enum rather than mislabel an undated facility page as a
  press release. Leave its publication date blank.
- **Word-for-word audit versus normalized matches.** The ordinary checker keeps
  the specified lowercase/typography normalization. The follow-up audit instead
  collapses whitespace only and compares quotations to freshly extracted cached
  source bytes. It found and corrected E0201's `Interest` to the source's
  `interest`, which the normal checker intentionally treats as equivalent.
  The retained M1 report identifies E0177 as its only unreadable quotation;
  all 172 committed M1 quotations and all 563 pre-correction M2 quotations were
  checked as a broader safeguard. Results and limits are in `out/quote_audit.md`.
- **Transactions before volume.** The dataset contains 16 acquisitions/equity/debt
  transactions and one separately labelled land-development LOI partnership,
  all announced since 2022 and linked to projects. An announcement and its
  closing are one transaction. The two concurrent TOR4 and TOR5 acquisitions
  are separate transactions expressly identified in the release, but their
  shared campus is counted once. No JV was inferred from a general partnership.
- **Campus consolidation and IDs.** P003 now covers TOR4 and TOR5 at 105 Clegg
  Road. The operator's [location listing](https://cologix.com/data-centers/page/3/)
  identifies TOR4 as Building B and TOR5 at the same address; the transaction
  release supplies their combined 14 MW. Temporary P025 was merged into P003
  and retired; it must never be reused. Its three temporary evidence rows were
  removed. The older 15 MW TOR4-only claim remains in evidence with the scope
  conflict explained. After the quotation correction, next IDs are P042, D018,
  E0574; gaps are intentional.
- **Transaction value is not cash drawn or project cost.** D004's USD130m is
  the entire credit facility, including CDPQ's USD75m portion. D006's CAD1.35bn
  is the announced ABS/DevCo package ceiling, including an accordion; D007's
  CAD150m is a later increment, not cumulative debt. D010's bare-dollar facility
  and uncommitted option have no confirmed currency, so value/currency stay
  blank. Placement agents and advisors are not labelled investors. Announced
  status is retained when closing is not directly established by a source.
- **Links can describe platform association.** D005–D008 link eStruxture's
  financing/recapitalization to its documented CAL-2 facility. These are
  representative operator associations, not assertions of site collateral or
  allocated proceeds. The deal source identifies the operator; project evidence
  identifies the facility it operates. Notes make the join explicit. Reject
  assigning the whole platform value to every site or claiming exhaustive links.
- **Backers have different roles.** Parent companies, platform equity investors,
  and named lenders can appear in `owners_backers`; notes identify their role.
  They do not all hold legal title to land. Composite fields may have several
  evidence rows that jointly support the named constituents. A source about
  a parent or investor class supports classification, while the project/transaction
  source establishes the relationship. No comprehensive capitalization table
  or ownership percentage is inferred. Prospective MOU partners at Keephills
  are not asserted to be committed equity investors.
- **One developer category.** `developer_type` uses exactly `BACKER_TYPES` and
  requires evidence. It describes the main developer/operator, so it is a single
  value; multiple owners remain in `backer_types`. Explicit communications/telco
  descriptions map to `telco`; colocation and digital-asset-mining descriptions
  map to `colocation` and `crypto_miner`. Infrastructure investment funds map
  to `infrastructure_fund`. AWS has direct hyperscaler wording in a public
  Senate transcript. Blank is preferable to a guessed category. A hyperscale
  building does not by itself make its operator a hyperscaler.
- **Two tag rules now examine both roles.** `hyperscaler_linked` checks for
  `hyperscaler` in either the developer category or backer categories.
  `pe_infra_pension_backed` checks either for `private_equity`,
  `infrastructure_fund`, or `pension`. Tags remain sorted and appear once, even
  when both roles qualify. The other four rules are unchanged. Tests cover
  true, false, blank, shared matches, invalid categories and missing evidence.
- **Power scope stays explicit.** Gross power remains `unspecified`, not inferred
  IT load or grid supply. Onsite generation at Foothills and Wonder Valley is
  excluded from data-centre MW. Hut 8's individually reported facility capacities
  are used without splitting a portfolio total; ownership there refers to
  equipment at leased sites. New rows each have a sourced capacity, backer or
  deal link. Former blank-capacity P010–P012 remain and now link to one portfolio
  acquisition. The new TRU row uses its newer late-2027 completion guidance.
- **Explicit Nominatim API choice.** The user deliberately authorized this API
  under its [published usage policy](https://operations.osmfoundation.org/policies/nominatim/).
  It permits small, one-time batches with one thread on one machine, an
  identifying User-Agent, caching and attribution, at no more than one request
  per second. Our shared fetcher uses two seconds and the project User-Agent.
  Only the fixed `/search` API call uses `request_once`; ordinary page access
  retains robots checks. There are no retries, autocomplete or scheduled jobs.
  Each invocation allows at most 40 new queries; this M2 run made 25 requests
  total, reusing shared-city results. HTTP 403/429 stops further API requests.
  `--provider geonames` allows switching off the API without changing code.
- **Location matching.** Require Canada, the reported province and a matching
  municipality name. Prefer a unique administrative boundary over a duplicate
  populated-place point; two different matching boundaries remain ambiguous.
  Québec City/Québec is the explicit English/French name equivalence. A province
  result cannot pass as a city. These fixes re-evaluated the saved Markham and
  Québec responses without new network calls. Province-only AWS regions use
  province points, never invented city locations. The validator requires a
  coordinate pair for every project and accepts `province` precision.
- **Offline fallback and actual outcome.** `scripts/geonames.py` can read the
  [GeoNames Canada dump](https://download.geonames.org/export/dump/CA.zip)
  locally, using the [published format and CC BY 4.0 license](https://download.geonames.org/export/dump/readme.txt).
  It derives province codes from the dump's ADM1 records, then requires a unique
  municipality/name match; it does not select the largest population. In this
  run the download host's cached robots policy disallowed access, so the real
  dump was not downloaded or used. Synthetic offline tests cover that path.
  The final fallback uses each project's official map: P017's IAAC GeoJSON,
  P038's provincial project map, and P039's provincial project map. Exact source
  coordinates and URLs are in `data/geocode_cache.json`; these are conservatively
  labelled `city`, meaning approximate reference points, not surveyed sites.
  Project-specific cache keys prevent one facility's point being assigned to
  every project in that municipality. All 40 rows are mapped; none claims site
  precision. Reject guessed coordinates or an unrelated same-name suburb.
- **Attribution and reproduction.** OSM/Nominatim data are attributed to
  OpenStreetMap contributors under ODbL in the geocoding report. The committed
  cache contains 25 query entries plus three project-source entries; raw bytes,
  failed attempts, response dates and robots policies remain in `cache/`.
  Re-running geocoding reuses these records and preserves the coarse precision.
  M3's map must display the precision and attribution.
- **`cryptography` is the seventh direct dependency.** The user requested it
  because pypdf needs it for the public regulator PDF's AES encryption. The
  PDF has no reading-password restriction; this adds extraction support, not
  a login or access bypass. E0177 now verifies against the downloaded file.
  The follow-up correction includes the full address and correct postal code;
  the PDF's stated update date is 2026-11-09. An offline AES
  PDF test protects this path. Retaining an avoidable manual exception was
  rejected after the user explicitly authorized the dependency.

## M0

- **Plain Python and CSV.** Use the standard `csv` module instead of pandas;
  strings preserve blanks and reported digits, and the steps are easy to inspect.
  `Decimal` checks numbers without changing the saved text. No framework or build tool.
- **One schema.** `scripts/schema.py` defines columns, enums, and evidence exemptions.
  All readers/writers import it instead of maintaining separate header lists.
- **Exact-value coverage.** Validate `(record_id, field, value)`, stronger than a
  record/field-only check. A differently valued conflict is allowed only with
  record notes and does not replace evidence of the selected value. A human must
  still judge quote relevance and which primary source is most recent.
- **Partial dates remain partial.** The recent-transaction tag uses an inclusive
  24-calendar-month window. A month/year counts only if its entire date range
  fits the window. Reject the alternative of silently assigning January 1 or
  the first day of a month. Leap-day subtraction clamps to February 28.
- **No implicit business classifications.** Backer and use-case fields need
  evidence just like names and numbers; empty inputs never trigger tags.
- **Offline, isolated tests.** Synthetic data in temporary directories tests
  failures without changing real CSVs or requesting websites. Empty CSVs pass
  structural validation but do not mean research milestones are complete.
- **Dependencies.** Only the six packages listed in HANDOFF.md are direct
  dependencies. No additions. Standard-library modules handle the rest.
- **Scope.** Make targets for later work are declared now, but M3 modules and
  deliverables are not fabricated. No Git metadata is written by this work.

## M1

- **One campus/region row, with explicit scope.** Q01's 60 MW refers to its
  Building B addition; QC2's 86 MW refers to the fully developed campus; Merritt's
  6.5 MW is an initial tenant allocation. Reject multiplying a shared figure
  across site rows or treating a phase as a campus total. AWS regions are in
  scope under HANDOFF.md but are not individual buildings. Future summaries
  must retain these limitations alongside separate MW-type totals.
- **Select the reported power type.** CAL-3 uses the government's 70 MW for
  computing equipment (`it_load`); its separate 90 MW design rating is noted.
  Sherwood uses the initial 300 MW provincial-grid allocation; Meta uses the
  970 MW Phase 1 grid allocation. We do not substitute generating-plant MW,
  add future expansions, or convert types. Generic power/gross-capacity claims
  remain `unspecified`. A source saying IT capacity or computing-equipment
  allocation supports `it_load`; explicit grid allocation supports `grid_power`.
- **Other controlled labels.** Named provinces become their two-letter codes.
  Open/in service/fully operational (or explicitly serving networks) becomes
  `operational`; explicit construction becomes `under_construction`. Ambiguous
  development language stays blank. Stated colocation, hyperscale/cloud,
  enterprise, AI, and sovereign AI uses map to the corresponding schema enums.
  Pension managers can be `pension`; an explicitly described telco can be
  `telco`. These are sourced classifications, not judgments about future deals.
- **Separate roles and amounts.** A named development partner is not automatically
  an owner or funder; a tenant is not an equity backer. The two populated
  investment fields are financing amounts with their scope, not total project
  cost. CAD 240 million is saved as 240000000 CAD and USD 75 million as 75000000
  USD, exact expansion into currency units required by the schema. No FX rates.
  Bare dollar signs, estimates without a currency, and economic-impact forecasts
  are not silently assigned CAD or treated as construction spending.
- **Primary releases first.** Company/government announcements supply most
  claims. Telehouse citations use its formal press-release archive. A Canadian
  Press report corroborates two Bell opening dates. Editorial blogs,
  directories, and aggregators are not dataset sources. Search is for leads;
  actual pages are fetched and cached for checking. The sole extraction
  exception is the building regulator PDF described below.
- **Dated snapshots.** SHA-256 of the exact URL names cached bytes and metadata.
  Successful pages, HTTP failures, redirects, network failures, and robots.txt
  are cached. Reuse never updates the original fetch date. `--refresh` explicitly
  replaces snapshots; it is not the default. It fetches each unique URL once
  per run. Record `last_verified` is the research review date and is not
  automatically advanced by replaying cached quote checks.
- **Access first.** A shared requests session names this project. A disk clock
  enforces at least two seconds per hostname across sequential command runs.
  Redirects are followed manually so each destination's robots policy is
  checked. robots.txt 404/410 allows access; other retrieval failures stop it.
  No retry loop, certificate bypass, browser automation, login, or paywall bypass.
  Do not run several network commands at once: the simple clock is not a
  concurrent rate limiter. Reject the complexity of parallel scraping.
- **Geocoding limitation, not invented locations.** Nominatim's public API usage
  policy permits some small batches, but its robots.txt disallows `/search`.
  AGENTS.md explicitly requires robots compliance, so the stricter rule wins.
  The geocoder ran and reports all 20 projects unresolved; 17 have blocked
  lookups and three lack a city/province pair. The 13 unique attempted queries
  are cached. No mirror endpoint, substitute coordinates, or private geocoder.
- **Quotes are checked, not certified.** BeautifulSoup reads page charset
  declarations and drops scripts, metadata, and explicit hidden elements.
  pypdf handles PDFs. Exact normalized substrings are `verified`; a partial-ratio
  score of at least 90 is `fuzzy`. Short error text cannot fuzzy-match a much
  longer quote. A changed digit can still score highly, so fuzzy always goes
  to manual review. Matching cannot establish scope, truth, or current status.
- **PDF exception.** E0177 supports MTL8's province with the public Régie du
  bâtiment du Québec register. Its indexed extract identifies MTL8 in Montréal,
  QC; the actual PDF was downloaded, but pypdf cannot extract this AES-encrypted
  file without `cryptography`. The quote remains explicitly unverified and is
  listed in `out/manual_check.md`. Reject adding another dependency for a
  single manual check. `unreachable` also covers unavailable text extraction;
  the report gives the exact reason so it is not mistaken for a dead URL.
- **Stable IDs.** Project IDs P001–P020 are retained. Evidence IDs have gaps after
  review removals; do not renumber them or reuse deleted IDs. Next new project
  ID is P021; next evidence ID is E0178.
