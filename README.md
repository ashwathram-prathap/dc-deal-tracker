# Canada Data Centre Deal Tracker

A public-source dataset of Canadian data-centre projects and transactions.
Each factual cell links to a short source quotation so the figures can be reviewed.

**Stage:** M0–M2 complete; M3 outputs implemented, with browser acceptance pending.
Stopped at M3; no M4 work. The dataset contains **40 projects**
across five provinces and **17 linked transactions since 2022**. Sixteen are
acquisitions or equity/debt financings; one is a separately labelled
land-development LOI partnership. All **565 evidence rows verify automatically**,
and `out/manual_check.md` has **0 exceptions**. Owner review is still pending.

All 40 projects have coordinates: 38 at city/approximate-reference precision
and two at province precision. The generated page embeds the data, code and map
outline. It needs no internet for the tracker; following source links does.

## Open the outputs

Run `make build`, then double-click [site/index.html](site/index.html). Deals
opens first. Both priority project filters apply to explicitly linked projects;
an older deal can remain visible because the same project has a newer transaction.
Each row opens its full record and evidence. Shared map points open every
co-located project, with MW type and geographic precision shown.

- [Excel workbook](out/Canada_Data_Centre_Tracker.xlsx): Summary, Projects, Deals,
  Evidence and Method sheets, with filters, frozen headers and source hyperlinks.
- [Deal brief](out/brief.md): five computed factual observations; the three
  opinion bullets are intentionally empty.
- [Summary](out/summary.json): computed counts and typed MW sums.
- `make audit`: print 10 random projects with all evidence and linked deals.
  For a repeatable sample: `.venv/bin/python -m scripts.audit --seed 42`.

**Verification limit:** Chrome aborted before opening the page in this
environment. Visual layout, DOM interactions and double-click acceptance are
unverified. No screenshot is claimed. Complete [the browser checklist](out/m3_checks.md)
before treating M3's acceptance criterion as passed.

## Setup and checks

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make check
```

`make check` validates the real CSVs and runs offline tests. It requires
coordinates for every project, evidence for populated factual fields, valid
links and current tags, plus output-generation tests. The Makefile uses
`.venv/bin/python`, so activating the environment is optional for make commands.
An optional JavaScript logic test uses an already installed Node executable;
it skips if Node is absent. No npm packages or JavaScript build tool are needed.

```sh
make sources   # check quotations against dated cached source pages
make geocode   # reuse location results; resolve new rows within policy limits
make tags      # regenerate six rules using today's local date
make build     # validate inputs, then regenerate all four outputs
make audit     # print a random evidence-review sample
```

`make sources` writes every non-exact match to `out/manual_check.md`; fetched
dates and errors are in `out/source_checks.json`. First reads fetch public
pages; later reads reuse `cache/`, including failures. To deliberately request
fresh snapshots, run `python -m scripts.check_sources --refresh`. This updates
quote matches, not the business interpretation or status of a project.

The user-authorized `cryptography` dependency lets pypdf read public AES-encrypted
PDFs. E0177 now includes the exact full address with postal code `H4S 0B9`.
Cologix's MTL8 page supplies additional primary city/province evidence. See
[the quotation audit](out/quote_audit.md) for that correction and E0201's
capitalization correction. There are seven direct dependencies; no frameworks
or build tools.

## Geocoding

The user explicitly chose Nominatim under its
[published usage policy](https://operations.osmfoundation.org/policies/nominatim/).
Small one-time batches must use one machine and thread, an identifying User-Agent,
no more than one request per second, caching and attribution. This implementation
uses two-second spacing, the project User-Agent and at most 40 new queries per
invocation. M2 made 25 API requests. Run only one network command at a time.
Ordinary source fetching still respects robots.txt.

The GeoNames Canada dump is the offline fallback. Its download host disallowed
automated access in this run, so it was not downloaded. P017, P038 and P039 instead
use approximate coordinates from their official project maps. These are labelled
`city`, never `site`. P013 and P014 have province-only markers. There are no
unmapped projects. See `data/geocode_cache.json` and `out/geocode_review.md` for
provenance, rejected queries and precision. To disable API calls, select
`python -m scripts.geocode --provider geonames`.

Location data: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
(ODbL). The optional [GeoNames dump](https://download.geonames.org/export/dump/readme.txt)
is CC BY 4.0. Project-source coordinates retain their original government URLs.
The embedded [Natural Earth outline](https://www.naturalearthdata.com/about/terms-of-use/)
is public domain; its provenance is in `data/canada_outline.json`. The map displays
attribution and precision and requests no external tiles.

## Sources and limits

Prefer company/government releases, then utility/regulator documents, filings
and reputable news. No paid databases, login-only sources or private information.
Unknown values stay blank. Exact text matching cannot establish whether a quote
supports its interpretation or remains current. The 565 evidence rows reuse
253 distinct URL/quotation pairs across 52 sources. Official facility pages
use the `company_page` source type rather than being labelled press releases.

MW types and currencies are never converted or combined. Scope can be a phase,
tenant allocation, campus total or gross power; onsite generation is not silently
recorded as data-centre load. Transaction values can be ceilings or portfolio
amounts. Platform links do not allocate financing to individual sites. Backers
may be parents, equity investors or lenders; read their role notes.

Counts include campuses and cloud regions, not only individual buildings, and
are a researched sample rather than a complete census. TOR4/TOR5 share one
campus row; two transactions link to it. Automatic tags apply written rules,
including the developer-category additions described in HANDOFF.md and DESIGN.md.
They are not forecasts or investment advice.

The summary fingerprints its source CSVs. If a CSV changes, rerun `make build`;
individual exporters reject a stale summary. If calendar-sensitive tags become
stale, run `make tags` before rebuilding. Source access dates are independent of
the build's as-of date. Nothing has been pushed, published or deployed.

## How this was built

AI-assisted development with Codex, following the owner's supplied specification.
The owner's code/data review is pending; start with the checklist at the top of
PROGRESS.md. LEARNING.md explains the concepts and DESIGN.md records tradeoffs.
