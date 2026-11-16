# M2 review — completed 2026-11-16; quotation audit completed 2026-11-16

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
