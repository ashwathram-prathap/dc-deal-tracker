# M1 review — completed 2026-11-16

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
