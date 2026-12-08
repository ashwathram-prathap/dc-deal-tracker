# Learning notes

## M5 — turning rows into a company prep snapshot

A stable company ID is a lookup key, not a researched business fact. Names from
existing rows become aliases for that key. Exact matching prevents two similarly
named companies being accidentally combined. Validation makes omissions visible:
a misspelled/new operator cannot silently produce an empty brief. Deal-party
exceptions are explicit and narrow, so a newly introduced party must be reviewed.
The registry does not add a current-ownership claim or a parent/subsidiary rollup.

A join connects records through a shared key. Here an operator alias connects a
project to a company. A transaction may connect through a named party or through
its existing project IDs. Those relationships mean different things. Cyxtera's
sale can appear in its history without making Cologix's current projects its own.
A platform financing linked to CAL-2 does not establish a CAL-2 allocation. The
brief keeps the original note and labels project-only associations.

There is a second subtle limit in the schema: owners_backers and backer_types
are two lists, not a list of name/type pairs. Pairing their first entries would
invent a relationship. We display the recorded sets with their supporting field
citations and project context instead. Likewise, a 70 MW IT-load figure and a
20 MW unspecified figure remain separate observations, without conversion.

One Python snapshot feeds both the page and Markdown files. This prevents the
browser and export from disagreeing about which deals belong in the last 24
months. The date is the build date, not the computer's changing clock while the
page is open. Calendar months preserve the month/day cutoff; a leap-day cutoff
clamps to February 28 when necessary. A date such as 2024-11 represents a whole
month. If the cutoff is 2024-11-30, that date cannot honestly be called recent or
older, because its possible range crosses the boundary.

A gap is a question to investigate. An empty investment_amount cell does not
mean zero investment, nor does an empty expected_online mean no opening plan.
The script lists actual blank key fields and copies existing notes. It does not
write a judgment about investment quality. “Sources checked on” refers to saved
source access dates and check results, whereas “build as of” is when outputs were
assembled. Rebuilding must not make old research look freshly verified.

HTML escaping makes source punctuation text rather than executable markup. The
page already contains every brief, so changing the native company picker only
hides and reveals articles; it makes no network request. A beforeprint event
opens details for the selected article, and afterprint restores the previous
open/closed state. Automated tests check this logic, but a real browser is still
needed to assess layout and printed page breaks.

### M5 quiz answers

1. **Why can a deal appear in a brief without its linked facility appearing as
   the company's own project?** A deal can name a historical seller/investor,
   while the project's developer_operator names another company. The deal-party
   join establishes involvement in a transaction, not current operation. An
   explicit project link is likewise only an association, labelled in the view.
2. **As of 2026-11-30, how should 2024-11-30, 2024-11 and a blank deal date be
   grouped?** The full date is recent because the cutoff is inclusive. The
   partial month crosses the cutoff and remains undetermined; blank is also
   undetermined. Neither should be silently filed as an older transaction.
3. **Why can a new build still say Sources checked on 2026-11-16, and what does
   an investment gap mean?** Build time is separate from the saved dated source
   checks. The build performs no source refresh. A blank investment field means
   the dataset does not establish a usable amount; it does not mean zero or
   prove no disclosure exists elsewhere.


## Map polish: why the display stays separate from the evidence

A cluster is a temporary group of nearby project markers. Its count describes
the current filtered display, so changing its size or colour must not change
CSV coordinates or project statuses. Every individual marker still uses its
existing status colour. We use three basic circle sizes and allow extra space
for unusually long counts, preserving the full number.

CSS rules can compete. Leaflet loads after the page's own stylesheet, and its
`.leaflet-marker-icon` rule uses `display: block`. Our former single-class rule
could lose that competition, breaking centring. Giving the cluster rule two
classes makes it more specific. Grid centring positions the count horizontally
and vertically, while `border-box` includes the white border in the intended
circle size. The 13px bold text has its own line height, so it does not inherit
an unsuitable one from the surrounding page.

GeoJSON stores shapes as longitude/latitude coordinates. A Feature combines one
shape with properties such as `province: "QC"`; a FeatureCollection contains all
13 province/territory features. A MultiPolygon lets an area include separate
islands, and inner rings preserve holes. The source already simplifies the map
at 1:50m scale. Our preparation keeps Canada, removes unused properties, rounds
display coordinates to three decimals and removes repeated neighbours. That
reduces file size without adding a GIS package. It is not a survey. Research
coordinates remain exact copies of the original CSV strings.

The builder embeds this GeoJSON alongside the records. A local `file://` page
therefore does not need to fetch a separate boundary file. A Leaflet pane is a
stacking layer: boundaries sit at 350, below markers at 600. Disabling pointer
events prevents a background province from intercepting a marker click. The
province code from the filter chooses a light fill; clearing the filter restores
the default fill, even after a filter combination that had no results.

A licence for map data is different from permission to use a hosted tile service.
Natural Earth's public-domain terms allow us to simplify and embed its shapes.
OSM data remains attributed, but its standard tile service also has usage rules,
including an HTTP Referer for web pages. Double-clicked local pages cannot supply
that. CARTO now requires a key. The muted Natural Earth basemap fits the existing
local-file format without either tile service. Leaflet's CDN still needs internet.

Tests check the generated data, icon sizes/counts and map API calls. They cannot
prove that the live browser paints or animates correctly. A browser check is
still needed for actual centring, unclipped text, clicks and highlights; the
current environment did not grant access to Chrome.

### Map-polish quiz answers

1. **Why can a later-loaded stylesheet break count centring, and how is this
   prevented?** A later rule wins when specificity ties. Our two-class cluster
   selector outranks Leaflet's one-class marker selector, preserving grid
   centring. An explicit text line height and border-box sizing keep the count
   and circle dimensions predictable.
2. **Why can the map geometry be simplified while project coordinates stay
   untouched?** The geometry is a separate, approximate visual reference asset
   with its own licence and provenance. Project coordinates are research
   values. Reducing the reference asset's precision does not alter those values
   or improve their stated city/province precision.
3. **Why use an embedded Natural Earth basemap instead of assuming a free tile
   URL is permitted?** Public-domain shape data permits embedding and changes.
   Hosted tile access has separate conditions: CARTO requires a key and OSM
   requires a web Referer for web pages, which the local-file demo cannot send.

M0 and M1 sections describe their historical snapshots. The M2 section below
explains the current developer tags, geocoding and PDF extraction changes.

## M0: why the foundation matters

CSV is a plain-text table. Reading it as strings preserves the difference between
an empty cell (unknown), zero (a number), and a reported decimal. The schema is
the contract: if a column is renamed or moved, validation catches it before a
later output could silently misread the data.

An identifier links a project to evidence without relying on a name staying the
same. A field's evidence row repeats its value deliberately: editing `10` to
`100` must not leave the old citation looking valid. This is traceability, not
proof. A person still needs to read whether the quotation actually supports the
claim and applies to the correct facility, scope, and date.

A validator returns a list of problems and a nonzero exit code. `make` stops on
that failure. Tests deliberately break small fixtures to show that mistakes are
caught. Production data stays separate from those synthetic test cases.

Tags are deterministic rules, not predictions. Given the same rows and as-of
date, they give the same output. Sorting tags makes changes easier to review.
Calendar months matter: 24 months is not always 730 days. A partial date is a
range, so a boundary month cannot safely be treated as a particular day.

### M0 quiz answers

1. **Why is matching evidence by record and field alone insufficient?** The
   saved value could have changed. The evidence must also match that value;
   a human then checks whether the quote supports it.
2. **Why keep an unknown capacity blank rather than set it to zero?** Zero is a
   factual quantity and would distort counts and totals. Blank records missing
   disclosure and needs no invented supporting citation.
3. **Why can a partial transaction date fail to trigger `recent_transaction`?**
   Part of its possible date range could be outside the inclusive 24-month
   window or in the future. The rule counts it only when the whole range fits.

## M1

### Why a citation is attached to a field

A release may name a company, a place, and a number without saying that the
number belongs to that particular building. Each evidence row therefore names
one record, one field, and the exact saved value. A short quotation may be
repeated for multiple fields. The reported verification percentage counts those
evidence rows; it is not a probability that every project fact is correct.

The research step needs judgment about what a source actually says. For example,
the TELUS release reports capacity for a three-site cluster, and Telehouse gives
a combined three-site IT-load figure. Neither supports assigning that whole
number, or one third of it, to each site. Those individual capacity fields stay
blank. An opening target is also not proof that a site opened.

### Why power and money need scope

IT load is the computing equipment's electrical capacity. Grid power covers
power supplied through the grid and can serve other loads too. A generator's
nameplate output is another quantity. You cannot substitute these numbers or
assume an efficiency factor. `unspecified` is an honest label when the source
does not tell us which type its MW figure represents.

Even matching MW types may refer to different things: an operating phase, an
expansion, a tenant allocation, or the eventual campus. Read
`capacity_phase_note` before comparing. CAL-3's 70 MW computing allocation comes
directly from a source; it was not calculated from the 90 MW design rating.

Similarly, money provided by a lender is not the cost of building a project.
`investment_scope` preserves that distinction. Expanding "CAD 240 million" into
240000000 CAD follows the schema's currency units without changing the amount.
Assigning CAD to a bare `$` sign or converting USD to CAD would add an unsupported
claim, so this dataset does neither.

### Why a text match is not a fact check

`normalize()` removes typography differences such as curly quotes and repeated
whitespace. An exact substring becomes `verified`. Rapidfuzz can find a near
match, but a quotation with a changed number can still get a high score. Those
rows are `fuzzy` and require manual review. A missing quotation is `not_found`;
an inaccessible page or failed text extraction is `unreachable`.

Every status other than `verified` goes into `out/manual_check.md`. Read the
reason: E0177's PDF was downloaded, but its encryption requires an optional
parser dependency. That is different from an HTTP error, and neither means the
underlying location claim is false. A human should open the linked source and
check it. Do not manually change generated `check_status` just to improve a score.

### Why caching and robots checks matter

A URL hash is a repeatable filename derived from the URL, not a password or a
claim that the contents are correct. Saving bytes, metadata, and dates lets us
reuse the same page for many factual fields without making repeated requests.
The saved request clock spaces accesses to a domain even across command runs.
All source commands run sequentially.

`make sources` uses a snapshot if one is cached. That is a repeatable check of
the downloaded content, not proof of a fresh live visit. `--refresh` requests a
new snapshot deliberately. Updating a quotation's match still does not update
the project's business facts automatically.

Geocoding turns a reported municipality into a map reference point; it cannot
tell us a facility's street location. This run could not reach the allowed
Nominatim search endpoint because robots.txt prohibits it under AGENTS.md's
rules. Three rows also lack a city/province pair. All coordinates are therefore
blank and the unresolved reasons are recorded. That is a useful result: it
prevents a future map from presenting invented precision.

### M1 quiz answers

1. **Why can an exactly verified MW quotation still be unsuitable for comparing
   two projects?** The two figures can describe different power types, phases,
   tenant allocations, or planned totals. Matching proves the words occur;
   it does not make their scope comparable. Read the type and phase note.
2. **Why are the individual TELUS cluster and Telehouse site capacities blank?**
   Their releases give combined figures without site allocations. Neither
   copying the total into each row nor dividing it equally is supported.
3. **Which quote-check statuses go to manual review, and why include fuzzy?**
   Every status except `verified`: fuzzy, not_found, unreachable, and unchecked.
   Fuzzy similarity may conceal a changed number or wording, so it cannot be
   treated as an exact quotation.

## M2: transactions, classifications and location precision

### Why transaction scope comes before totals

An acquisition buys an asset or company; an equity raise contributes ownership
capital; debt financing creates borrowing capacity. These are different events.
A transaction announced and then closed is still one transaction. Buying three
facilities in one portfolio is also one transaction. Conversely, the Cologix
release explicitly identifies two concurrent transactions at one shared campus:
the TOR4 partnership-interest purchase and the TOR5 asset acquisition. That is
two deals linked to one project row, P003. A retired ID is never given to a new
project, which keeps earlier references understandable.

A loan commitment, a ceiling, and money already borrowed are different amounts.
D006's CAD1.35bn package comprises CAD750m ABS and up to CAD600m development
financing; that development portion includes a CAD300m accordion. An accordion
is an option to increase a facility subject to its terms, not cash already paid.
D007 records a later CAD150m issuance, not the entire program again. D010 leaves
its amount blank because the cited dollar figures have no stated currency.
These rows should not be summed as if they were all new construction spending.

A platform transaction concerns a company with several sites. Linking it to an
operated facility shows the company relationship, but does not establish that
the money funded that particular building. That is why the eStruxture deal
notes explain the representative CAL-2 link. The source checker finds words;
it cannot decide whether you misunderstood the deal perimeter or financing terms.

### Why developer and investor categories are separate

A developer/operator runs or builds the project. A backer can be its parent,
an equity fund, or a named lender. A tenant renting compute capacity is another
role again. Knowing the operator does not disclose every shareholder or prove
who owns the land. Some backer descriptions in this dataset refer to the parent
platform; Hut 8's filing explicitly describes equipment at leased HPC sites.

The new `developer_type` is one evidence-backed category for the main operator.
`backer_types` can contain multiple categories because several backers can have
different roles. Both use the same allowed vocabulary defined once in the
schema. The two amended tags examine the union of those inputs. A Python set
makes repeated categories count once; sorting the resulting tags makes output
consistent. Neither a tenant's name nor the word “hyperscale” in a building
advertisement automatically classifies its operator as a hyperscaler.

Changing a factual classification requires evidence for the new exact value,
then regenerating tags. Changing only a company name would not be enough.
Synthetic test fixtures are the safe place to try made-up classifications;
research CSVs only contain sourced claims.

### Why a marker is not a street address

Latitude and longitude locate a point. `geo_precision` tells the reader what
that point represents. City points are approximate references; a province-only
AWS region gets a province marker. None of this snapshot's 40 coordinates is
claimed as a surveyed site location. Three city-precision points come from
approximate maps in the projects' official records.

Nominatim's public API permits the small one-time use that the user explicitly
chose. We use one process, an identifying User-Agent, two-second spacing and
cached results. A matching province and country protect against same-name
places. Markham appeared twice as a municipal boundary and a place point;
choosing the single boundary is different from arbitrarily choosing one of two
municipalities. Québec City is the English name for Québec, but a Québec province
result must still be rejected when a city is requested.

The GeoNames fallback reads a country dump locally; its province identifiers
are not assumed to be ISO codes. Its real download was blocked by that host's
robots policy in this run, so the last three points came from official project
maps. They have separate `project:P...` cache keys: a facility's map point must
not become the answer for every future project in the same municipality.

### Why adding one package fixed E0177

PDF encryption can be present even when anybody can open the document without
a password. pypdf delegates some AES operations to `cryptography`. Installing
that user-authorized dependency let the downloaded government register be
extracted and checked. It also revealed that the old quoted postal code did not
match this snapshot. The quote was corrected to the actual short address excerpt
that supports Québec; its generated status then became `verified`.

All 563 evidence rows now verify automatically, but there are 252 distinct
URL/quotation pairs. The same quote supports several fields. Neither number is
a probability of correctness or a replacement for reading the sources.

### M2 quiz answers

1. **How can a dataset with 100% verified quotations still mislead when comparing
   transaction values?** Text presence does not establish comparable scope. A
   portfolio price, project loan, package ceiling, uncommitted accordion and
   drawn cash differ. Read the transaction notes, currencies and source wording;
   do not add them as interchangeable new investment.
2. **What must change when a developer's classification changes from telco to
   hyperscaler while its backer type is blank?** Obtain evidence for the new
   `developer_type` value, update the field, then run `make tags`. The
   `hyperscaler_linked` tag will appear because the developer qualifies; a blank
   backer does not block it. The stable project ID stays the same.
3. **Why store precision separately, and why not reuse one project-map point for
   all projects in that city?** The same coordinate format can describe a city,
   province or exact site, so the label prevents false precision. A project map
   describes that particular project. Reusing it for another site would invent
   a shared location; separate project cache keys prevent that mistake.

## M3 — how outputs stay tied to evidence

M4 below supersedes this section’s historical SVG map and offline-map behaviour.

### A transaction is defined by what was bought

Date and party names are duplicate-check clues, not a transaction's identity.
D002 buys CIM's TOR4 partnership interests; D016 buys the TOR5 facility. Their
release expressly distinguishes the purchases. Completed-ownership wording
supports D002's closing; future-tense wording does not establish D016's closing.
Elapsed time alone is not evidence that an announced transaction closed.

### Compute aggregates once

`summary.py` computes counts, typed MW sums, tags and the five brief observations.
The page, workbook and brief reuse that summary. Raw record values still come
from CSV. This avoids different outputs independently calculating inconsistent
totals. Input-file fingerprints reject an old summary after a CSV changes;
run `make build` again to regenerate a consistent set. A fingerprint proves
the bytes match, not that the underlying claim is true.

`Decimal` adds reported numbers without binary rounding artifacts. MW totals
stay separate by type, but even one type can mix a planned campus with an
operating phase. A correct sum is therefore not operational capacity. The brief
focuses on transaction activity and does not sum incomparable financing amounts.

### Carry the application inside the local file

Browsers restrict local-file requests, so fetching separate CSVs is unreliable
after double-clicking an HTML file. The builder instead embeds JSON, CSS,
JavaScript and the map outline. The browser reads its already loaded data;
there is no server or runtime internet dependency. Source templates stay separate
for readability while the delivered HTML remains one file.

Escaping HTML tag delimiters protects the inline JSON block. The UI uses
`textContent` so quotations remain text. Excel source strings are explicitly
text too, preventing a leading equals sign from becoming a formula. Actual
capacity, coordinate and amount columns are numeric.

### Filters follow project links

The Deals view joins each deal's `project_ids` to the project records. Both
priority filters must match the same linked project: the filter cannot borrow
one condition from one project and another from a different project.

A project can have an old acquisition and a recent financing. It receives the
recent-transaction tag because of the financing, but both deals remain linked.
The project filter is therefore not a deal-date filter. Read each date/status.

### Map precision is information

Decimal coordinates can identify only a city reference point. Precision stays
next to locations and coordinates; MW type stays next to capacity. Projects at
the same point keep their original coordinates and open a shared list instead
of being moved to invented positions. The Natural Earth outline provides
geographic context, not surveyed site boundaries.

### Tests establish different things

Python tests check arithmetic, blanks, source fidelity and workbook structure.
JavaScript logic tests check filters and formatting. Neither proves that a full
page renders correctly. Chrome aborted before loading the page here, so browser
acceptance remains pending; use `out/m3_checks.md`. Likewise, printing an audit
sample is not the same as personally reviewing its sources.

### M3 quiz answers

1. **Why keep D002 and D016, and why do their statuses differ?** They purchase
   different interests/assets: TOR4 partnership interests versus the TOR5
   facility. The release says the former ownership was acquired and describes
   the latter in future tense as a separate concurrent transaction.
2. **Why can the recent-transaction filter show an older deal?** It selects
   projects with at least one qualifying recent linked transaction. A selected
   project can also have older linked deals, whose dates remain unchanged.
3. **Why embed JSON and reject stale summaries?** Embedded data avoids local-file
   fetch restrictions. Input fingerprints prevent outputs from combining edited
   records with aggregate figures from an older CSV snapshot.

## M4 — review and explain the result

### A source can support a broad label while a later source supports a better one

Fengate's stake increase is real, but an acquisition label loses information about
the surrounding capital restructuring. The later primary adviser source names
D005 a recapitalization. A specific enum lets the deal ledger preserve that fact
and keeps it out of the acquisition and standalone financing counts. One deal
has one type, so reclassification changes subtotals without adding a transaction.
The date column means announcement date; a later final closing does not create
another deal or require inventing a June closing stage.

### Normalize values without rewriting history

A company may use a long name and a short name for itself. Leaving both in entity
fields can split filters and counts. Here the source explicitly says they are
the same, so a small approved alias map chooses eStruxture. Evidence values must
match the record's canonical value. Quotations remain literal; changing the words
inside a quote would erase the source distinction we are documenting.

This differs from guessing that similar names identify the same company. The
validator knows one sourced alias; it does not merge arbitrary entities.

### Clustering solves a display problem

Several city-level records share a point. A cluster shows how many project
markers it contains, then zooms or fans them out so each can be selected. The
plugin temporarily arranges markers around the shared point; it does not turn
city coordinates into site addresses. The popup reads the stored coordinates
and precision from the project row, not the temporary display position.

The project list calls the plugin's `zoomToShowLayer` before opening a popup.
That is why even a marker hidden inside a cluster has an individual route.
`fitBounds` includes all marker coordinates on first opening; rebuilding the
cluster group after filtering keeps its count aligned with visible projects.

### Keep a network failure small

The HTML still embeds its records, UI and geographic outline. Only opening Map
loads the two browser libraries from the CDN. CSS loads first, Leaflet JS next,
and markercluster after Leaflet because the plugin needs Leaflet's functions.
A Promise represents that loading result; `await` waits for dependencies in the
right order without blocking the rest of the interface. Failure produces a
visible message and leaves the local project list and evidence usable.

Pinned versions make changes deliberate. Integrity hashes ask the browser to
reject bytes that differ from the reviewed library files. Neither pinning nor
hashes proves our map implementation is correct; actual browser acceptance is a
separate check. The map's CDN requirement is now explicit in README and Method.

### A QA sample checks interpretation, not only string matching

A checker can find a quote while the quote is too weak to establish ownership,
or while a note contradicts current columns. The fixed sample found both kinds
of presentation issue: four ownership quote selections were strengthened and
P013's stale coordinate note was corrected. Capacity scope, coarse location and
platform financing caveats survived the review. A randomly selected sample
avoids choosing only rows we already expect to pass, but it cannot certify every
unsampled claim.

Tests with Leaflet doubles establish that our code calls the intended API with
all project markers and sensible bounds. They cannot show that real CDN assets
render, cluster, spiderfy or accept keyboard input in a browser. PROGRESS records
that outstanding acceptance check rather than treating mocked calls as visual QA.

### M4 quiz answers

1. **Why did D005's classification change without increasing the deal count?**
   The primary adviser explicitly calls the same transaction a recapitalization.
   Its June announcement and October final closing are not separate deals.
   One existing row changes type; acquisition and recapitalization subtotals change.
2. **Why do literal quotations still contain eStruxture Data Centers?**
   The source establishes that name as an alias of eStruxture. Record and evidence
   values use the canonical name so joins and filters agree, while quotations
   preserve what the source actually said.
3. **What does a cluster count mean, and what can the map tests not prove?**
   It counts project markers grouped for display, including co-located city or
   province reference points. It is not a count of buildings at an exact site.
   The test doubles check our API calls; browser rendering, real expansion and
   interaction still need a browser check.
