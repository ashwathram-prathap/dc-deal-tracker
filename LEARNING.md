# Learning notes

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
