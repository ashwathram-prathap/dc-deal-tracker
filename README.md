# Canada Data Centre Deal Tracker

A public-source dataset of Canadian data-centre projects and transactions.
Each factual cell links to a short quotation so the figure and its scope can be reviewed.

**Stage:** M5 Company brief implemented: 23 mapped companies and Markdown snapshots.
Actual browser acceptance remains pending, as explained below. The dataset has
**40 projects**, **17 linked transactions since 2022**, and **567 evidence rows**.
All quotations verify automatically in dated snapshots (**100.00%**);
`out/manual_check.md` has **0 exceptions**. These are text checks, not a claim that
the owner has reviewed every fact.

## Open and demo

Run `make build`, then double-click [site/index.html](site/index.html). No server
is needed. **Company brief opens first with eStruxture selected.** Search by
canonical name or an exact recorded alias, then use the company picker. The
single view includes projects, recorded backers with sources, recent deals,
blank key fields and original caveats. Older deals, scope notes and source
quotations expand in place. The brief ignores the separate ledger filters.

Recent company deals use their own announcement dates in the displayed inclusive
24-calendar-month window. Partial dates qualify only if their whole range fits;
uncertain boundary dates, future dates and missing dates stay in a separate group.
Recorded source-check dates are distinct from the build date. The existing
2026-11-16 checks were not refreshed in M5.

Use **Print company brief** to print only the selected company, including expanded
older deals, scope notes and evidence; the prior expansion state is restored
after printing. Long company histories may take several pages. Markdown exports
are in [out/briefs/](out/briefs/), starting with [eStruxture](out/briefs/C001.md).

Deals, Projects and Map retain their existing filters. In the Deals ledger,
an older deal can remain visible when its linked project has another recent
transaction. Every ledger record still expands to its full fields and evidence.

**Map needs internet access** to load Leaflet 1.9.4 and Leaflet.markercluster 1.5.3
from the pinned unpkg CDN. Click a numbered cluster to zoom or fan out coincident
markers, then select an individual project. The initial map fits all markers;
filters refit the visible set. The project list also opens each marker. All
40 projects have coordinates: 38 city/approximate points and two province points.
MW type and location precision stay visible. No point claims a surveyed site.

The data, UI and all 13 Natural Earth province/territory boundaries are embedded.
Neutral cluster circles grow by count; single markers retain status colours.
The province filter lightly highlights its boundary. Tables, evidence and the
project list work offline, even if the CDN fails. Following source links needs
internet. The light, public-domain Natural Earth basemap does not request street
tiles. CARTO requires an API key, and OSM's tile policy requires an HTTP Referer
that a double-clicked local file cannot supply. Open Map once before a demo to
check that its libraries load, then return to Company brief.

- [DEMO.md](DEMO.md): two-minute click path and five figures generated from the summary.
- [Excel workbook](out/Canada_Data_Centre_Tracker.xlsx): Summary, Projects, Deals,
  Evidence and Method; filters, frozen headers and source hyperlinks.
- [Deal brief](out/brief.md): five computed observations; My read bullets left empty.
- [Summary](out/summary.json): counts and reported MW sums separated by type.
- [M4 QA report](out/m4_qa.md): the fixed 10-project source review and corrections.
- [PROGRESS.md](PROGRESS.md): review checklist, quiz, exercise and current limitations.

Screenshot placeholder: add a real screenshot after browser acceptance. No
rendered screenshot is available from this environment.

**Browser verification limit:** The latest preview attempt found no browser
access host, and native Chrome access was not approved. Browser rendering, actual cluster expansion,
keyboard/DOM interactions and double-click acceptance have not been verified here.
The passing JavaScript tests check application logic and Leaflet API calls with
test doubles; they do not render Leaflet. Use the M5 review block in PROGRESS.md
before treating browser acceptance as passed.

## Setup and commands

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make check
```

The Makefile uses `.venv/bin/python`, so activation is optional for make commands.
`make check` validates the research CSVs and runs offline tests for evidence
coverage, types, links, tags, source matching, geocoding and output generation.
Optional JavaScript checks use an existing Node executable and skip if it is
absent. No npm installation, framework or JavaScript build tool is required.

```sh
make sources   # check quotes against dated cached source snapshots
make geocode   # reuse location results; new queries stay within policy limits
make tags      # regenerate the six rules using today's local date
make build     # summary, site, workbook, dataset brief, company briefs and DEMO.md
make briefs    # validate, refresh summary, write out/briefs/<company_id>.md
make audit     # print ten random projects with evidence and linked deals
```

For M4's reproducible sample:

```sh
.venv/bin/python -m scripts.audit --seed 20261116
```

Builders need no network or research cache. The summary fingerprints all four
CSVs, including companies.csv; individual exporters reject a stale summary after an edit. Run `make build`
again, and `make tags` first if date-sensitive tags have become stale. Builders
overwrite generated outputs, including DEMO.md; edit `scripts/demo.py` to change
its click path. Source access dates remain separate from the build as-of date.

`make sources` writes every non-exact match to `out/manual_check.md`; metadata is
in `out/source_checks.json`. First reads fetch public pages; later reads reuse
`cache/`, including failures. An intentional live refresh uses
`python -m scripts.check_sources --refresh`. This checks text presence and does
not update business interpretations or infer a closing from elapsed time.

There are seven direct Python dependencies. The user-requested `cryptography`
package enables pypdf to extract the public AES-encrypted regulator PDF. E0177's
correct full address ends in `H4S 0B9`; Cologix's MTL8 page also supports city and
province. See [the earlier quote audit](out/quote_audit.md). Browser map libraries
are declared separately in `scripts/map_assets.py` with pinned URLs and integrity
hashes; Python does not install or download them during a build.

## Sources, names and transaction scope

Prefer company/government releases, utility/regulator documents, filings, then
reputable news. No paid databases, login-only sources or private information.
Unknown values remain blank. Quotations are at most 40 words and retain literal
wording; matching is not certification of support, truth or current status.
The 567 evidence rows reuse 255 distinct URL/quotation pairs across 53 URLs.

`data/companies.csv` contains stable `company_id`, `canonical_name` and semicolon
`aliases` copied exactly from existing operator/party fields. The canonical name
must itself be a recorded alias. Names are not fuzzy-matched, and parent/subsidiary
names are not merged. Hut 8 / Hut 8 Mining Corp. is the one multi-name entry,
already equated by D015's existing summary. All non-empty developer/operator
names must map. Deal-party names must map unless explicitly exempted as an
existing financing/property/asset counterparty in `scripts/companies.py`.
Unknown new parties fail validation; historical operators have their own entries.

Only projects naming the selected operator are listed as its projects. A deal
can match a named party or a linked project; link-only matches are labelled and
do not assert ownership or a site allocation. Backer names and types stay as
recorded sets because the CSV does not pair each name with a type. Gaps describe
blank cells in this dataset, not proof of an absent public disclosure.

The explicit eStruxture alias is standardized in project, deal and evidence
values; original names remain in quotations. D005 is a `recapitalization`,
supported by the primary adviser's release, and counted once. Its June date is
an announcement date; the source reports final closing in October. Separate
TOR4 and TOR5 purchases D002/D016 remain two transactions linked to one campus.

MW types and currencies are never converted or combined. Even a sum within one
MW type mixes phases and statuses; it is not capacity in service. Transaction
values may be ceilings, portfolio amounts or property prices. Platform links do
not allocate financing to sites. Backers can be parents, equity investors or
lenders; read the role notes. Counts include campuses and cloud regions and are
a researched sample, not a complete census. Automatic tags follow written rules;
they are not forecasts or investment advice.

## Geocoding and attribution

Nominatim is used under its
[published usage policy](https://operations.osmfoundation.org/policies/nominatim/):
one machine/thread, an identifying User-Agent, caching and at most one request
per second for light use. The implementation uses two-second spacing and a
40-new-query limit per invocation. M2 made 25 API requests; M4 made none. Run
only one network command at a time. Ordinary source fetching respects robots.txt.

The GeoNames Canada dump is the offline fallback. Its download host disallowed
access during M2, so the real dump was not downloaded. Three remaining projects
use their own official maps, labelled `city`/approximate; P013/P014 use province
points. None is unmapped. See `data/geocode_cache.json` and `out/geocode_review.md`.
`python -m scripts.geocode --provider geonames` disables public API calls.

Location data: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
(ODbL), plus the official project maps recorded in the cache. The optional
[GeoNames dump](https://download.geonames.org/export/dump/readme.txt) is CC BY 4.0.
The embedded [Natural Earth 1:50m admin-1 geometry](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_50m_admin_1_states_provinces.geojson)
is [public domain](https://www.naturalearthdata.com/about/terms-of-use/). Its
provenance and all 13 divisions are in `data/canada_provinces.geojson` (244 KB).
The one-time preparation script is `python -m scripts.prepare_boundaries`;
it uses the polite fetch cache. `make build` reads the prepared file without
network access. Geometry is approximate display context, not legal/site boundaries.

## How this was built

AI-assisted development with Codex, following the owner's supplied specification.
The owner's code/data review remains pending. The neutral interface uses no
third-party firm identity. LEARNING.md explains the concepts; DESIGN.md records
choices and alternatives. Nothing has been pushed, published or deployed.
