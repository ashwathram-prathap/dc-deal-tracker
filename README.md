# Canada Data Centre Deal Tracker

A public-source dataset of Canadian data-centre projects and transactions.
Each factual cell links to a short source quotation so the figures can be reviewed.

**Stage:** M0 and M1 complete. The dataset has 20 projects across five named
provinces (one project's province is blank). There are no deal rows yet. The
site, workbook, and brief are M3 work and do not exist yet.

Screenshot: to be added when the site exists.

## Setup and checks

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make check
```

`make check` validates the real CSVs and runs offline tests. `make tags` regenerates
the six documented tags using today's local date. Each script also runs as
`python -m scripts.<name>` inside the virtual environment. The Makefile uses
`.venv/bin/python` so activating the environment is optional for `make` commands.

```sh
make sources   # check quotes; reuse the dated page cache
make geocode   # attempt municipality lookups; retain unresolved blanks
make tags      # regenerate the six rules
```

`make sources` reports exact matches separately from fuzzy matches and writes
every exception to `out/manual_check.md`. The fetched dates and errors are also
in `out/source_checks.json`. The first run fetches public pages; subsequent runs
reuse `cache/`, including failed requests. To deliberately request new snapshots,
use `python -m scripts.check_sources --refresh`. This refreshes quote matches,
not the factual interpretation or current business status of each project.

The current snapshot has one manual quote check: an encrypted government PDF
whose text needs an optional cryptography dependency not in the approved list.
It is public and linked in the report. No extra dependency was added for it.

All coordinates remain blank. Nominatim's robots.txt disallows `/search`, so
the script stops before that endpoint. It also cannot query rows lacking a
reported municipality/province. See `out/geocode_review.md` and the committed
`data/geocode_cache.json`; neither contains guessed coordinates. The
[Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/)
requires an identifying User-Agent, at most one request per second, attribution,
and caching; small batches must use one machine and one thread. Our shared
fetcher uses at least two seconds between requests to a domain, including
robots.txt and redirects, and obeys the stricter access prohibition.

`make build` and `make audit` are reserved for M3; their modules are intentionally
absent. The eventual Leaflet map will require internet for its library/tiles,
even though the page itself will open locally. No site has been generated yet.

## Sources and limits

Prefer company and government releases, then utility/regulator documents,
filings, and reputable news. No paid databases, login-only sources, or private
information. Unknown values stay blank. Source text supports facts; automatic
matching cannot prove that a quote supports an interpretation. MW types and
currencies are never converted or combined. Tags apply written rules and are
not forecasts or investment advice. Counts include campuses and cloud regions,
not just individual buildings. Phase and tenant allocations are explicitly
identified in `capacity_phase_note`; they are not interchangeable with campus
totals. Statuses are source-reported and some are blank. Source matching does
not establish that an older announcement is still current.

## How this was built

AI-assisted development with Codex, following the owner's supplied specification.
Code and data review by the owner is pending; the review checklist is in
PROGRESS.md. LEARNING.md explains the code and DESIGN.md records tradeoffs.
