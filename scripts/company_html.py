"""Render escaped company snapshots using the same model as Markdown exports."""

from html import escape

from scripts.company_briefs import BACKER_NOTE, SOURCE_DATE_NOTE, matching_evidence


def text(value):
    """Make every stored value inert HTML text."""
    return escape(str(value), quote=True)


def source_link(url, label):
    """Limit clickable links to the public HTTP(S) source scheme."""
    if not url.startswith(("https://", "http://")):
        return text(label)
    return f'<a href="{text(url)}" target="_blank" rel="noopener noreferrer">{text(label)}</a>'


def citations(brief, ids):
    """Link evidence IDs to their source, with field/value context in the title."""
    evidence = {item["evidence_id"]: item for item in brief["evidence"]}
    links = []
    # One link per source/field/value avoids repeating the same backing quote per site.
    seen = set()
    for evidence_id in ids:
        item = evidence[evidence_id]
        key = (item["source_url"], item["field"], item["value"])
        if key in seen:
            continue
        seen.add(key)
        title = item["field"] + ": " + item["value"] + " — " + item["quote"]
        links.append(f'<span title="{text(title)}">{source_link(item["source_url"], evidence_id)}</span>')
    return '<span class="brief-citations">' + " ".join(links) + '</span>'


def project_html(project, brief):
    """Display capacity scope and location precision beside their values."""
    capacity = (project["capacity_mw"] + " MW · " + project["capacity_mw_type"]
                if project["capacity_mw"] else "Capacity unreported")
    place = ", ".join(filter(None, [project["city"], project["province"]])) or "Location unreported"
    ids = matching_evidence(brief["evidence"], project,
                           ["name", "developer_operator", "status", "capacity_mw", "capacity_mw_type", "capacity_phase_note", "city", "province"])
    return (f'<tr><th scope="row">{text(project["name"])}<small>{text(project["project_id"])}</small></th>'
            f'<td>{text(project["status"] or "Unreported")}<small>{text(place)} · '
            f'{text(project["geo_precision"] or "unreported")} precision</small></td>'
            f'<td>{text(capacity)}<small>{text(project["capacity_phase_note"])}</small>{citations(brief, ids)}</td></tr>')


def deal_html(item, brief):
    """Keep amount, currency, scope and relationship context in one deal card."""
    deal = item["record"]
    amount = deal["value_currency"] + " " + deal["value_amount"] if deal["value_amount"] else "Amount unreported"
    ids = matching_evidence(brief["evidence"], deal,
                           ["date", "deal_type", "acquirer_investor", "target_counterparty", "value_amount", "value_currency", "status", "summary"])
    scope = text(deal["notes"] or "Scope unreported")
    return (f'<article class="brief-deal"><h4>{text(deal["deal_id"])} · {text(deal["date"] or "Date unreported")} · '
            f'{text(deal["deal_type"].replace("_", " "))}</h4>'
            f'<p><strong>{text(amount)}</strong> · {text(deal["status"] or "Status unreported")}</p>'
            f'<p>Counterparty / other parties: {text("; ".join(item["counterparties"]) or "Unreported")}</p>'
            f'<p class="brief-muted">{text(item["association"])}. {text(deal["summary"])}</p>'
            f'<details class="brief-scope"><summary>Amount scope / caveat — read with value</summary><p>{scope}</p></details>'
            f'{citations(brief, ids)}</article>')


def sources_html(brief):
    """Keep exact quotes and all conflicting evidence available under the URL list."""
    parts = ['<details class="brief-sources"><summary>Sources used · URLs &amp; field evidence</summary>',
             f'<p>{text(SOURCE_DATE_NOTE)}</p><ul>']
    for source in brief["sources"]:
        parts.append('<li>' + source_link(source["url"], source["name"]) +
                     ' · accessed ' + text(", ".join(source["dates"])) +
                     '<details class="brief-evidence"><summary>Field values &amp; verbatim quotes</summary><ul>')
        for item in source["evidence"]:
            parts.append(f'<li><strong>{text(item["evidence_id"])} · {text(item["record_id"])} · '
                         f'{text(item["field"])}</strong>: {text(item["value"])} · {text(item["check_status"])}'
                         f'<blockquote>{text(item["quote"])}</blockquote></li>')
        parts.append('</ul></details></li>')
    parts.append('</ul></details>')
    return "".join(parts)


def render_company_html(brief, selected=False):
    """Offer a compact overview with expandable long caveats and older history."""
    company = brief["company"]
    hidden = '' if selected else ' hidden'
    parts = [f'<article class="company-brief" data-company="{text(company["company_id"])}"{hidden}>',
             f'<div class="brief-heading"><h2>{text(company["canonical_name"])}</h2>',
             f'<p>Sources checked on {text(", ".join(brief["checked_on"]) or "unreported")} · '
             f'build as of {text(brief["as_of"])}</p></div>',
             '<p class="brief-muted">A snapshot of recorded projects and deals; not a complete portfolio or capitalization table. '
             'Saved source checks, not a live refresh.</p><div class="brief-grid">',
             '<section class="brief-card"><h3>What it runs or develops</h3>']
    if brief["projects"]:
        parts.append('<table class="brief-projects"><caption class="sr-only">Recorded projects</caption>'
                     '<thead><tr><th>Project</th><th>Status / location</th><th>Capacity / scope</th></tr></thead><tbody>')
        for project in brief["projects"]:
            parts.append(project_html(project, brief))
        parts.append('</tbody></table>')
    else:
        parts.append('<p>No projects name this company as developer/operator in the dataset. Portfolio and project-level key fields are not established here.</p>')
    parts.append('</section><section class="brief-card"><h3>Who backs it</h3>')
    for group in brief["backers"]:
        parts.append(f'<p><strong>{text(group["names"] or "Backers unreported")}</strong><br>'
                     f'Types: {text(group["types"] or "Unreported")}<br>'
                     f'<small>Recorded for {text(", ".join(group["project_ids"]))}</small>'
                     f'{citations(brief, group["evidence_ids"])}</p>')
    if not brief["backers"]:
        parts.append('<p>Backers and backer types are not recorded against this company’s own projects.</p>')
    parts.append(f'<p class="brief-muted">{text(BACKER_NOTE)}</p></section>')
    parts.append('<section class="brief-card"><h3>Deals in the last 24 months</h3>'
                 f'<p class="brief-muted">{brief["window_start"]} through {brief["as_of"]}, inclusive; announcement dates.</p>')
    for item in brief["deals"]["recent"]:
        parts.append(deal_html(item, brief))
    if not brief["deals"]["recent"]:
        parts.append('<p>No recorded deals in this window.</p>')
    parts.append('<details class="brief-older"><summary>Older deals</summary>')
    for item in brief["deals"]["older"]:
        parts.append(deal_html(item, brief))
    if not brief["deals"]["older"]:
        parts.append('<p>No recorded older deals.</p>')
    parts.append('</details>')
    if brief["deals"]["undetermined"]:
        parts.append('<details><summary>Dates not established within either period</summary>')
        for item in brief["deals"]["undetermined"]:
            parts.append(deal_html(item, brief))
        parts.append('</details>')
    parts.append('</section><section class="brief-card brief-gaps"><h3>What the sources don’t say</h3>'
                 '<p class="brief-muted">Gaps for human judgment: blank cells in this dataset, not proof that no disclosure exists.</p><ul>')
    for gap in brief["gaps"]:
        parts.append(f'<li><strong>{text(gap["record_id"])}</strong>: {text(", ".join(gap["fields"]))} unreported.</li>')
    if not brief["gaps"]:
        parts.append('<li>No blank key fields in selected rows; coverage may still be incomplete.</li>')
    parts.append('</ul><details class="brief-caveats"><summary>Recorded caveats · project and deal notes</summary><ul>')
    for caveat in brief["caveats"]:
        parts.append(f'<li><strong>{text(caveat["record_id"])}</strong>: {text(caveat["text"])}</li>')
    parts.append('</ul></details></section></div>')
    parts.append(sources_html(brief))
    parts.append('</article>')
    return "".join(parts)
