# M3 implementation checks — 2026-11-16

## Automated checks

- Final `make check`: validator passed and **125 tests passed**, including
  **18 JavaScript logic assertions** using the existing Node executable.
- `make build` creates the summary, HTML page, Excel workbook and brief.
- A fresh copy containing only `data/`, `scripts/` (including templates) and
  `Makefile` rebuilt all four outputs using the installed requirements.
  No cache, previous output, network request or Git metadata was needed.
- Build tests check typed MW sums, exact decimals, blanks, unique project links,
  stale-summary rejection, embedded source fidelity, script injection, numeric
  Excel cells, literal formula-like source text, source hyperlinks, shared
  Method wording and empty opinion bullets.
- JavaScript logic tests execute the production functions with synthetic
  controls. They cover both priority filters, linked-project AND semantics,
  older deals linked to recent-transaction projects, empty results, accent
  search, sorting, missing values, currency, MW type and geographic precision.
  These tests do not render a browser DOM or CSS layout.
- `make audit` printed 10 distinct random projects, all their fields and
  evidence, and linked transactions with their evidence. Running the command
  does not constitute the manual source review reserved for M4.

## Browser acceptance remains pending

The installed Chrome executable reports its version, but its headless process
aborted during macOS application registration before opening the HTML file.
No screenshot, visual inspection, DOM rendering test or double-click browser
acceptance test completed in this environment.

The HTML embeds all records, styles, JavaScript and sourced map geometry. It has
no runtime script/CSS dependency or external tile request. That design and the
passing logic/structure checks do not replace the outstanding browser check.

## Manual acceptance checklist

1. Double-click `site/index.html`. Deals should open first with 17 records and
   both priority project filters visible above the table.
2. Expand D002 and D016. Their source describes separate TOR4 partnership-interest
   and TOR5 facility purchases; statuses are closed and announced respectively.
3. With other filters clear, check these expected counts computed from the CSVs:

   | Project filters | Deals | Projects / map list |
   | --- | ---: | ---: |
   | None | 17 | 40 |
   | PE / infrastructure / pension backed | 13 | 12 |
   | Recent transaction | 12 | 6 |
   | Both | 11 | 5 |

   These are expected results, not observations from a browser run. The recent
   project filter can include an older transaction linked to the same project.
4. Search for a nonexistent term and check the empty state. Clear filters and
   sort date and capacity in both directions. Amount sorting groups currencies.
5. Select Map. Every project should have a marker at its retained coordinates.
   Shared points overlap; the list makes each project reachable. Select P013 for
   province precision and P002 for a co-located group. Its project link should
   open the expanded project row.
6. Inspect E0177's full `H4S 0B9` address and the Cologix location evidence.
   Quotations should be visible as text with clickable source links.
7. Narrow the window: controls should wrap and wide tables should scroll within
   their container.
8. Open the workbook: check five sheets, filters, frozen headers, source links
   and numeric MW cells with type labels. The brief should contain five factual
   deal observations and three empty opinion bullets.

M3's implementation and command checks are complete. Browser acceptance remains
unverified. No M4 work or publication was undertaken.
