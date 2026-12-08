# HANDOFF: Canada Data Centre Deal Tracker

Owner: Ashwathram Prathap. Builder: Codex CLI, running locally on my MacBook Air.
Standing rules are in AGENTS.md. This file is the spec. If the two conflict, AGENTS.md wins.

---

## 1. Goal

Build a **sourced, deal-focused map of the Canadian data centre buildout**. It should be something a Deals team (due diligence, M&A, integration and separation, private equity and infrastructure clients) could open and immediately see:
- who is building what, where, how big, and how far along;
- who owns or funds it (hyperscaler, telco, private equity, infrastructure fund, pension, utility, government);
- which transactions have already happened (acquisitions, joint ventures, capital raises, project financing);
- which projects look like **future deal activity**, based on written rules, not guesses.

**Audience:** one senior Deals professional, shown in a 2-minute live demo on my laptop, followed by an Excel file he can keep. It has to look credible to someone who reads diligence reports for a living. That means **accuracy and traceability matter more than polish or row count.**

**Success criteria (all required):**
1. 40 or more Canadian projects and 15 or more transactions since 2022-01-01. Every factual cell is backed by evidence.
2. At least 90% of evidence quotes are found automatically on the live source page. The rest are listed for me to check by hand.
3. `site/index.html` opens by double-clicking (no server) and shows a map, a filterable and sortable table, a deals tab, a summary strip and a methodology tab.
4. `out/Canada_Data_Centre_Tracker.xlsx` has clean sheets: Projects, Deals, Evidence, Summary, Method.
5. `out/brief.md` is a one-page brief. Every number in it is computed by a script.
6. `make check` passes. The tests cover the validator, tagging rules, quote matching and the build.

## 2. Scope

**In scope:** data centre projects physically in Canada that are operating, under construction or announced since 2020 (older operating sites are fine if a major operator still runs them). This includes colocation, hyperscale and cloud regions, AI or "sovereign AI" compute facilities, and crypto-mining sites being converted to AI/HPC. Transactions involving Canadian data centre assets or operators.

**Out of scope:** server rooms inside offices; anything outside Canada; forecasts; any non-public information; scraping paid databases.

## 3. Research method (how Codex finds the data)

Codex does the research itself with web search and fetches, then records the evidence.

**Search leads.** These are places to start looking, NOT facts. Verify everything; drop anything you can't source.
- Provincial programs: Alberta's AI data centre strategy and AESO large-load connection documents; Hydro-Québec power allocations for data centres; Ontario IESO and Ontario government announcements; BC Hydro.
- Hyperscaler and cloud investment announcements in Canada (Microsoft, AWS, Google, Oracle) and their Canadian regions.
- Colocation operators active in Canada (for example eStruxture, Cologix, Equinix, Digital Realty, Vantage, QScale, ThinkOn, Q9/Rogers history) and their expansion and acquisition news.
- Telco AI and sovereign compute announcements (for example Bell, TELUS, Rogers).
- Large proposed AI campuses in Alberta and elsewhere, and their power partners.
- Federal sovereign compute strategy announcements (Government of Canada, ISED).
- Private equity, infrastructure fund and pension investors in Canadian data centres (for example Brookfield, CPP Investments, OMERS, Caisse/CDPQ, PSP, Ontario Teachers'), only where there is a Canadian asset.

**For every project:** find a primary source first. Then add reputable news only for fields the primary source doesn't cover. Record the evidence while you research, not after.

## 4. Data model

All data is UTF-8 CSV in `data/`. Dates are ISO `YYYY-MM-DD`. If only the month or year is known, use `YYYY-MM` or `YYYY` and don't invent a day. `snake_case` everywhere.

### 4.1 `data/projects.csv` (one row per project or campus)

| column | type | rules |
|---|---|---|
| project_id | str | `P001`, `P002`, ... stable, never reused |
| name | str | as the developer names it |
| developer_operator | str | main company building or running it |
| developer_type | str | one sourced value from the same enum as `backer_types`; blank if unknown (M2 user amendment) |
| owners_backers | str | `;`-separated, as named in sources |
| backer_types | str | `;`-separated from: hyperscaler, telco, colocation, private_equity, infrastructure_fund, pension, utility, government, energy_company, crypto_miner, other |
| province | str | two-letter code (QC, ON, AB, BC, ...) |
| city | str | municipality as reported |
| lat, lon | float | from geocoding (section 5.4); unresolved blanks fail the M2 marker-coverage check |
| geo_precision | str | `city`, `site`, or `province`; province-only records use a province reference point (M2 user amendment) |
| capacity_mw | float | as reported; blank if not disclosed |
| capacity_mw_type | str | `it_load`, `grid_power`, `unspecified` |
| capacity_phase_note | str | e.g. "phase 1 of planned total"; free text from source |
| power_source | str | as reported (grid/hydro, natural gas, ...) |
| status | str | one of: announced, permitting, under_construction, operational, paused, cancelled |
| announced_date | date | first public announcement |
| expected_online | str | as reported (a year or quarter is fine) |
| investment_amount | float | as reported, in units of `investment_currency` (no conversion) |
| investment_currency | str | CAD, USD, ... |
| investment_scope | str | what the figure covers, from the source |
| use_case | str | `;`-separated from: colocation, hyperscale_cloud, ai_compute, sovereign_ai, enterprise, crypto_to_ai, other |
| auto_tags | str | **generated** by `scripts/tag.py`; never edit by hand |
| analyst_note | str | opinion; empty or starts with `DRAFT:` |
| last_verified | date | date the evidence was last checked |
| notes | str | conflicts, caveats |

### 4.2 `data/deals.csv` (one row per transaction)

| column | type | rules |
|---|---|---|
| deal_id | str | `D001`, ... |
| date | date | announcement date |
| deal_type | str | acquisition, merger, joint_venture, equity_raise, debt_financing, project_financing, recapitalization, partnership, divestiture, other; recapitalization added in M4 for a sourced restructuring of capital/ownership counted once |
| acquirer_investor | str | `;`-separated |
| target_counterparty | str | |
| project_ids | str | `;`-separated links to projects.csv (may be blank) |
| value_amount | float | only if disclosed |
| value_currency | str | |
| status | str | announced, closed, terminated |
| summary | str | one neutral sentence in your own words |
| notes | str | |

### 4.3 `data/evidence.csv` (one row per fact claim)

| column | rules |
|---|---|
| evidence_id | `E0001`, ... |
| record_id | a project_id or deal_id |
| field | the column it supports (e.g. `capacity_mw`) |
| value | the value as recorded in the data file |
| source_url | the exact page (not a homepage) |
| source_name | publisher |
| source_type | press_release, company_page, government, regulator_utility, filing, news; company_page labels an official facility page requested in the M2 quotation correction |
| published_date | if shown |
| quote | verbatim, 40 words or fewer, contains or clearly states the value |
| accessed_date | date fetched |
| check_status | **generated** by `check_sources.py`: verified, fuzzy, not_found, unreachable, unchecked |

**Fields that require evidence when non-empty:** every column in 4.1 and 4.2 except: ids, lat, lon, geo_precision, auto_tags, analyst_note, last_verified, notes. (`summary` needs evidence of the underlying fact.) One evidence row can support several fields if the quote covers them all; in that case give one row per field.

## 5. Pipeline (scripts in `scripts/`, all runnable as `python -m scripts.<name>`)

### 5.1 `schema.py`
The single definition of columns, allowed values and required-evidence fields. Every other script imports it. No column list is duplicated anywhere else.

### 5.2 `validate.py`
Checks and prints a clear error list (file, row, column, problem), exiting non-zero on any error:
- headers match the schema exactly; ids are unique and well-formed; enum values are allowed;
- dates parse; numbers parse and are positive; currency present when an amount is present;
- `capacity_mw_type` present when `capacity_mw` is present;
- every non-empty evidence-required field has at least one evidence row with matching `record_id` + `field`;
- every evidence row points to an existing record, has a URL, and has a quote of 40 words or fewer;
- `deals.project_ids` all exist; `analyst_note` empty or starts with `DRAFT:` (until I remove the prefix myself);
- `auto_tags` equals what `tag.py` would generate (stale tags fail).

### 5.3 `check_sources.py`
For each evidence row: fetch the page (cached in `cache/` keyed by URL hash; 2-second per-domain delay; 20-second timeout; User-Agent `dc-deal-tracker/0.1 (student research project)`), extract visible text with BeautifulSoup, normalize (lowercase, collapse whitespace, straighten quotes and dashes), then:
- exact normalized substring → `verified`
- else rapidfuzz `partial_ratio` ≥ 90 → `fuzzy`
- else → `not_found`; network or HTTP error → `unreachable`

Write results back to `check_status`. Print a summary (counts and %). Write `out/manual_check.md` listing every non-verified row with its URL so I can check it by hand. PDFs: extract text with pypdf. JavaScript-only pages will fail; that's expected, so list them.

### 5.4 `geocode.py`
M2 user amendment: use the public Nominatim API under its published usage policy, with the project User-Agent, one process on one machine, at most 1 request/second, cached responses, and about 40 lookups total. The implementation uses the existing stricter two-second spacing and a 40-new-query limit per invocation. Query `"<city>, <province>, Canada"`; province-only projects query the province and use `geo_precision = province`. This API authorization supersedes M1's crawler-robots restriction only for this endpoint. Ordinary source fetching still respects robots.txt.

If a city cannot resolve, use the GeoNames Canada dump offline, then the project's own sourced address/map coordinates, with precision labelled honestly. Cache provenance in `data/geocode_cache.json` and raw responses in `cache/`. Leave anything still unresolved blank, list it in PROGRESS.md, and do not pass the all-project marker check. Policy links and alternatives are in DESIGN.md.

### 5.5 `tag.py`: rule-based deal tags (section 6)
Writes `auto_tags` deterministically (sorted, `;`-separated).

### 5.6 `summary.py`
Computes into `out/summary.json`: as-of date; projects by province, status, backer type and use case; total reported MW **separately for each capacity_mw_type**; count with disclosed investment; deals by year and type; tag counts; evidence verification %. Every number in the site, Excel and brief comes from this file.

### 5.7 `build_site.py` → `site/index.html`
One self-contained file. Data is embedded as inline JSON (because `fetch()` doesn't work over `file://`; explain this in LEARNING.md). Leaflet and OpenStreetMap tiles from a CDN are allowed (needs internet during the demo; note it in README).

M4 user amendment: use Leaflet.markercluster from a CDN, with numbered clusters
that zoom/spiderfy and retain an individually clickable marker for every project.
Fit the initial view to all markers. Keep the design neutral, without third-party
firm branding or colours. The implementation uses the embedded Natural Earth
outline and requests no external tiles; CDN libraries still require internet.
Map-polish follow-up (2026-11-18): the embedded light basemap now uses Natural
Earth admin-1 province/territory polygons, with thin outlines and a selected
province highlight. Neutral cluster circles grow by count; individual status
colours remain. No research data changes or external tiles are included.
- **Header:** title, "as of" date, summary strip (projects, provinces, reported MW by type, deals, % evidence verified).
- **Map tab:** one marker per project, coloured by status, with a legend. Popup shows name, developer, backers, MW + type, status, tags and a link to its table row.
- **Projects tab:** a table with text search; filters for province, status, backer type, use case and tag; click-to-sort columns; each row expands to show its evidence (quote + source link).
- **Deals tab:** a table with the same behaviour.
- **Method tab:** sources policy, the tag rules in plain English, limits ("public sources only; MW types aren't comparable; not investment advice"), and "Built by Ashwathram Prathap with AI-assisted development (Codex)".
- **Style:** clean, professional, high contrast, readable on a laptop at arm's length. System font. No emoji. No dark patterns.

### 5.8 `export_xlsx.py` → `out/Canada_Data_Centre_Tracker.xlsx` (openpyxl)
Sheets: Summary (key figures + as-of date), Projects, Deals, Evidence (URLs as hyperlinks), Method (same text as the site). Bold frozen header row, autofilter, sensible column widths, numbers stored as numbers.

### 5.9 `brief.py` → `out/brief.md`
One page: title; as-of date; coverage line; **5 factual observations**, each a sentence filled in from `summary.json` (e.g. "X of Y projects with disclosed backers include private equity, infrastructure or pension capital"); then a section **"My read (Ashwathram to write)"** with 3 empty bullets; then a short method/limits note. No adjectives that the data doesn't support.

### 5.10 `audit.py`
Prints 10 random projects with all their evidence, so I can spot-check by hand.

### 5.11 `demo.py` (M4)
Writes `DEMO.md` with the two-minute click path and five figures read from the
same checked `summary.json`. Included in `make build` so the guide stays current.

## 6. Deal tag rules (the only auto tags)

| tag | rule |
|---|---|
| `pe_infra_pension_backed` | backer_types contains private_equity, infrastructure_fund or pension, or developer_type equals any of these |
| `recent_transaction` | the project appears in a deals row dated within 24 months of the as-of date |
| `large_scale` | capacity_mw ≥ 100 (any type; the site shows the type next to it) |
| `early_stage` | status is announced or permitting |
| `ai_focused` | use_case contains ai_compute, sovereign_ai or crypto_to_ai |
| `hyperscaler_linked` | backer_types contains hyperscaler or developer_type equals hyperscaler |

Each tag has unit tests for true, false and blank-field cases.

## 7. Repo layout

```
dc-deal-tracker/
  AGENTS.md  HANDOFF.md  PROGRESS.md  LEARNING.md  DESIGN.md  README.md
  Makefile  requirements.txt  .gitignore
  data/ projects.csv deals.csv evidence.csv geocode_cache.json
  scripts/ __init__.py schema.py validate.py check_sources.py geocode.py tag.py summary.py build_site.py export_xlsx.py brief.py audit.py
  site/ index.html (generated)
  out/  summary.json brief.md manual_check.md Canada_Data_Centre_Tracker.xlsx (generated)
  tests/ test_validate.py test_tag.py test_check_sources.py test_build.py fixtures/
  cache/ (gitignored)
```
`requirements.txt`: requests, beautifulsoup4, rapidfuzz, pypdf, cryptography, openpyxl, pytest. The user authorized cryptography in M2 to extract public AES-encrypted PDFs. The csv module remains the chosen CSV reader.
`.gitignore`: .venv/, cache/, __pycache__/, .DS_Store

## 8. Tests
- validate: a fixture with each kind of error produces exactly that error; a clean fixture passes.
- tag: every rule (true, false, blank).
- check_sources: normalization; exact, fuzzy and not-found cases on saved HTML fixtures (no network in tests).
- build: the site builds from fixtures, contains the embedded JSON and every project id; the xlsx opens with the expected sheet names.

## 9. README.md
What it is (2 lines), screenshot placeholder, how to run, sources policy, limits, how it was built ("AI-assisted development with Codex; I designed the spec, reviewed the code, verified the data"). Keep my contribution honest; don't overstate it.

## 10. Milestones (stop after each one)

**M0: Skeleton (small).** venv, requirements, Makefile, schema, validate, tag, tests, empty CSVs with headers, PROGRESS/LEARNING/DESIGN/README stubs. *Done when:* `make check` passes on empty data and on fixtures.

**M1: First 20 projects.** Research and record 20 projects across at least 4 provinces with full evidence; run geocode and check_sources. *Done when:* validate passes, at least 90% of evidence is verified or fuzzy, and manual_check.md lists the rest.

**M2: 40+ projects and 15+ deals.** Expand coverage; add the deals table since 2022 and link deals to projects. *Done when:* the same checks pass and the success-criteria counts are met (if fewer real, sourceable items exist, stop and say so; never pad).

**M3: Outputs.** summary, site, Excel, brief, audit. *Done when:* `make build` works from a clean checkout, the site opens by double-click, and build tests pass.

**M4: Polish + demo prep.** Do a QA pass of 10 random rows yourself and fix them. Finish Method text, README and DESIGN. Write `DEMO.md`: a 2-minute click path through the site (what to click, in what order), plus the 5 numbers from summary.json I should know by heart. Don't put any words in my mouth about the person I'm presenting to.

**M5: Company brief (user amendment, 2026-11-30).** Add an exact-name company
registry, validate operator/party mapping, and make Company brief the first/default
tab with eStruxture selected. Show recorded projects, backer sets and citations,
recent deals plus expandable older history, blank key fields and original caveats,
and dated sources. Use one shared snapshot model for the site and one Markdown
brief per company via `make briefs` (also included in `make build`). Provide print
styles and an eStruxture-first two-minute demo. No new research; only correct the
stale Q01 backer-classification note. Test mappings, gaps, brief exports and the
inclusive 24-calendar-month date window. Run `make build` and `make check`.

Each milestone ends with the PROGRESS.md review block (AGENTS.md "How we work").

## 11. Explicitly not wanted
- No LLM API calls in the pipeline (no API keys; Codex is the researcher, scripts are the checker).
- No server, database, React or build step.
- No forecasts, valuations or "deal probability" scores.
- No publishing anywhere.
