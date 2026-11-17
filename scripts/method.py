"""Keep the site's and workbook's methodology wording identical."""


METHOD = [
    ("Scope", "Publicly sourced Canadian data-centre projects and transactions. A row can represent a site, campus or cloud region. This is a researched sample, not a market census."),
    ("Sources", "Prefer company/government releases, then utility/regulator documents, securities filings and reputable news. Official facility pages can establish locations. No paywalled, login-only or confidential sources."),
    ("Evidence", "Each populated factual field links to a source URL, a verbatim quotation and an access date. Verified means the normalized quotation appears in a dated fetched snapshot. It does not certify the claim or its interpretation. Fuzzy and unreadable quotes require manual review."),
    ("Unknowns", "Blank source cells remain blank. The page displays an em dash for an unreported value; it does not mean zero. Status reflects the captured source, not an inferred current state."),
    ("Power", "MW values retain their reported type: it_load, grid_power or unspecified. These types are not comparable. Within a type, sums still mix phases, dates and statuses and are not operational capacity. No power-type or currency conversion is made."),
    ("Location", "Every coordinate is labelled city, province or site precision. City includes approximate official project-map points. Numbered clusters zoom or fan out coincident markers so each project can be selected. This display layout does not change stored coordinates. The outline supplies geographic context, not site boundaries."),
    ("Transactions", "An announcement and its closing count once. Distinct asset and partnership-interest purchases can share a date and parties. D002 is the TOR4 partnership-interest purchase; D016 is the separate TOR5 facility acquisition. The source establishes closed and announced status respectively."),
    ("Recapitalizations", "A sourced recapitalization is classified separately from acquisitions and equity raises and counted once. D005 increased Fengate's eStruxture stake through a recapitalization. Its date is the June announcement; a later primary adviser release reports October final closing. This is not a second transaction."),
    ("Company names", "An explicitly sourced alias can be standardized in record and evidence values. eStruxture Data Centers and eStruxture use the canonical name eStruxture. Verbatim quotations, URLs and publisher names retain their source wording. Other entities are not merged by name similarity."),
    ("Capital and ownership", "Recorded backers may be parents, equity investors or lenders; consult each row's role notes. A platform transaction link does not allocate proceeds to a project. Loan ceilings, accordions, portfolio recapitalizations and property prices are not interchangeable, so transaction amounts are not summed."),
    ("Filters", "The prominent filters select projects using their generated tags. On Deals, project filters require a linked project that satisfies all selected project filters. A recent-transaction project can link to older deals; use the deal dates to assess each transaction."),
    ("pe_infra_pension_backed", "The developer type or a backer type is private_equity, infrastructure_fund or pension."),
    ("recent_transaction", "The project links to a transaction dated within the preceding 24 calendar months, inclusive of the as-of date. A partial date qualifies only when its whole possible range falls inside that window."),
    ("large_scale", "Reported capacity is at least 100 MW, with its reported MW type shown."),
    ("early_stage", "Status is announced or permitting."),
    ("ai_focused", "Use case includes ai_compute, sovereign_ai or crypto_to_ai."),
    ("hyperscaler_linked", "The developer type or a backer type is hyperscaler."),
    ("Map access and attribution", "Map uses Leaflet 1.9.4 and Leaflet.markercluster 1.5.3 from a CDN and requires internet access. Tables, project lists and evidence are embedded and remain available if the CDN fails. No external map tiles are requested. Location data: © OpenStreetMap contributors (ODbL), plus official project maps in geocode_cache.json. Country outline: Natural Earth, public domain."),
    ("Limits", "Public sources only. MW types are not comparable; values and statuses may describe different dates or phases. Not investment advice."),
    ("Authorship", "Built by Ashwathram Prathap with AI-assisted development (Codex). Owner review is ongoing."),
]
