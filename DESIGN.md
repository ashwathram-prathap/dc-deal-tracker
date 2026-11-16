# Design decisions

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
