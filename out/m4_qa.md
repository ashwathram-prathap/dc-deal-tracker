# M4 source QA — 2026-11-16

Reviewer: Codex. This is a source/interpretation review, not a claim that the owner
has reviewed the data or that browser acceptance passed.

## Sample and method

Sampled **10 projects without replacement**, before inspecting the findings,
using `random.Random(20261116).sample(projects, 10)` in CSV order. The selection
is reproducible with:

```sh
.venv/bin/python -m scripts.audit --seed 20261116
```

Selected, in order: P014, P041, P027, P022, P034, P021, P001, P037, P013, P023.
The sample has **108 project-evidence rows**, **57 distinct URL/quotation pairs**
and **19 source URLs**. Reviewed populated fields, their quotations and the
relevant source context for identity, location, ownership role, MW scope/type,
status and dates. Blanks were retained when no evidence established a value.
Source snapshots are dated 2026-11-16 and were reused from cache; this is not a
new live refresh of every page. Geocoding provenance and precision were checked
against the row; no coordinates were moved.

`out/m4_audit.txt` saves the reproducible audit command output, including linked
deals. The 10-row source-review claim below concerns the selected projects;
D005 received the additional targeted transaction review described afterward.

## Row findings and disposition

| Project | Evidence reviewed | Source context and result |
| --- | --- | --- |
| P014 — AWS Canada (Central) Region | E0110–E0115, E0435 (7 rows) | [AWS release](https://press.aboutamazon.com/2023/12/aws-launches-second-infrastructure-region-in-canada) establishes the existing Quebec region, AWS/Amazon relationship and availability. [Senate transcript](https://sencanada.ca/en/content/sen/committee/451/soci/37ev-57676-e) explicitly calls AWS a hyperscaler. Region is not a building; municipality and MW remain blank, marker remains province precision. No change. |
| P041 — 1452 McGill Road | E0555–E0563 (9 rows) | [TRU's April 2026 update](https://inside.tru.ca/2026/04/09/tru-community-trust-advances-data-centre-development/) identifies the address, TrueNorth developer, construction and late-2027 completion. [Bell's May 2025 release](https://www.newswire.ca/news-releases/bell-canada-increases-sovereign-ai-capacity-with-bell-ai-fabric-875549746.html) supplies 26 MW for the first TRU facility, not the combined pair. Existing notes correctly prefer the later completion target. MW stays unspecified; no owner or developer category inferred. No change. |
| P027 — Mississauga | E0340–E0350, E0564, E0569 (13 rows) | [2024 Hut 8 report](https://www.sec.gov/Archives/edgar/data/1964789/000155837025001996/hut-20241231x10k.htm) reports the named asset's 0.9 MW and ownership table context; ownership refers to equipment at a leased HPC site. [Detailed earlier filing](https://www.sec.gov/Archives/edgar/data/1731805/000110465922035369/tm228214d4_ex99-4.htm) identifies Mississauga; Toronto in the later table is the market label. [Acquisition release](https://www.prnewswire.com/news-releases/hut-8-announces-acquisition-of-teragos-data-center-business-301464778.html) supports Hut 8's mining category; the site's colocation use does not imply a crypto-to-AI conversion. Existing notes explain these distinctions. No change. |
| P022 — VAN5 | E0274–E0282, E0416–E0419 (13 rows) | [Cologix release](https://cologix.com/news/cologix-grows-canadian-presence-with-acquisitions-and-expanded-capacity/) identifies the newly acquired Vancouver facility and 1.2 MW without an IT/grid label. [Stonepeak recapitalization release](https://cologix.com/news/stonepeak-successfully-completes-3-0-billion-equity-recapitalization-portfolio-company-cologix/) supports the platform backer, not site-specific lending. Replaced weak ownership excerpts in E0278/E0417 with explicit acquisition wording, read together with the named-facility paragraph. No owner/value change; status remains blank. |
| P034 — MTL-2 | E0485–E0496 (12 rows) | [Opening release](https://www.estruxture.com/press-releases/estruxture-data-centers-celebrates-official-opening-of-mtl-2-facility) establishes the opening and **planned total** 30 MW, not 30 MW already operating. [Fengate release](https://fengate.com/news/fengate-closes-record-1-8-billion-estruxture-data-center-deal) supports platform backers and the explicit company-name alias. Standardized developer/evidence value to eStruxture; preserved the original quotation. |
| P021 — CAL-2 | E0178–E0185, E0397–E0399 (11 rows) | [March 2023 opening release](https://www.estruxture.com/press-releases/estruxture-officially-opens-its-second-data-center-in-calgary-reinforcing-the-companys-commitment-to-growing-its-business-in-canada) supports Calgary, opening and 20 MW of untyped power. Municipality/province and platform backer sources are distinguished in notes. Standardized developer/evidence value to eStruxture. Financing links remain representative operator associations; no site proceeds allocation. |
| P001 — CAL-3 | E0001–E0011, E0394–E0396 (14 rows) | [Alberta inventory](https://majorprojects.alberta.ca/details/eStruxture-CAL-3-Data-Centre/11416) supports 70 MW for computing equipment within a separate 90 MW design rating and construction status. [Tenant release](https://www.estruxture.com/press-releases/estruxture-announces-coreweave-as-anchor-tenant-for-cal-3-its-landmark-ai-ready-facility-in-alberta) supports Rocky View County and scheduled second-half 2026 opening, which does not establish operation. Announcement dateline and platform backer evidence remain qualified in notes. No change. |
| P037 — Beacon Indus Data Centre Hub | E0516–E0524 (9 rows) | [Alberta project listing](https://majorprojects.alberta.ca/details/Beacon-Indus-Data-Center-Hub/11492) reports 1,200 MW total project capability and proposed status. [Related developer source](https://majorprojects.alberta.ca/details/Beacon-Heartland-Artificial-Intelligence-Hub/11493) explicitly establishes Beacon Group's controlling interest in the developer. This does not establish site funding, approval or IT load. Existing notes distinguish the older generation rating. No change. |
| P013 — AWS Canada West (Calgary) Region | E0104–E0109, E0434 (7 rows) | [AWS release](https://press.aboutamazon.com/2023/12/aws-launches-second-infrastructure-region-in-canada) places infrastructure near Calgary, Alberta without an exact site municipality. Corrected the stale note saying coordinates were blank: city is blank, but the marker is province precision. No location, capacity or investment was inferred. |
| P023 — MTL12 | E0283–E0291, E0420–E0423 (13 rows) | [Cologix acquisition release](https://cologix.com/news/cologix-grows-canadian-presence-with-acquisitions-and-expanded-capacity/) reports the acquired Montréal facility's 1.6 MW. The regulator excerpt establishes municipality/province, not MTL12 ownership. Stonepeak's separate platform evidence remains qualified. Replaced the heading-only ownership excerpts E0288/E0421 with explicit acquisition wording, read with the named-facility paragraph. No owner/value change; status remains blank. |

## Additional requested corrections

- **Names:** P021/P034 developer fields and D005–D008 counterparties now use
  `eStruxture`. Evidence values E0181, E0220, E0228, E0238, E0251 and E0486 match.
  Fengate explicitly identifies the longer name as eStruxture. Source quotations
  were not altered by normalization; their literal longer names are correct.
  A validator guard rejects this known alias in entity/evidence values.
- **D005:** the June Fengate release describes increased ownership and new
  capital, while the [October 16 primary adviser release](https://www.kirkland.com/news/press-release/2024/10/kirkland-advises-fengate-on-largest-data-center-transaction-in-canada)
  explicitly identifies a recapitalization. `acquisition` captured the stake
  increase but was too broad for the whole transaction. Use the new
  `recapitalization` enum and count the deal once. E0224 now supports that type;
  E0574 supplements summary support and E0575 supports closed status. The later
  source reports final closing in October; June 19 remains the announcement
  date. The note records both sources without inventing an interim-closing date.
  No ID was retired or reused; the transaction count stays unchanged.

## Quote checks and limitations

After corrections, `make sources` reports **567 / 567 verified (100.00%)** and
**0 rows** in `out/manual_check.md`. This includes every affected evidence row.
An additional comparison against all cached extracted source texts, collapsing
whitespace only and preserving case/punctuation, found **0 mismatches among all
567 quotes**. There are **255 distinct URL/quotation pairs across 53 URLs**.

The random review found the stale P013 note and weak ownership quote selections;
no unsupported numeric replacement was needed. Exact quotes alone do not certify
interpretation, current ownership, operational capacity or market completeness.
The sample does not establish that every unsampled claim is correct. Human owner
review and actual browser rendering/cluster interaction acceptance remain pending.
