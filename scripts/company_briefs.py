"""Build company snapshots from existing rows; never infer missing business facts."""

import argparse
from datetime import date

from scripts.common import date_bounds, split_values
from scripts.companies import company_index, deal_parties
from scripts.output_common import add_output_arguments, load_bundle, write_text
from scripts.tag import is_recent, two_years_before


PROJECT_GAP_FIELDS = {
    "capacity_mw": "capacity", "status": "status", "owners_backers": "backers",
    "backer_types": "backer types", "investment_amount": "investment",
    "expected_online": "expected_online",
}
DEAL_GAP_FIELDS = {
    "date": "announcement date", "status": "status", "value_amount": "deal amount",
    "acquirer_investor": "investor / acquirer", "target_counterparty": "target / counterparty",
}
SOURCE_DATE_NOTE = (
    "Recorded evidence access dates and saved check statuses; building this brief "
    "does not recheck sources. Text matches do not certify current facts."
)
BACKER_NOTE = (
    "Recorded against the listed projects; may describe platform parents, equity investors "
    "or lenders. Types describe the recorded set, not a name-by-name classification."
)


def blank_fields(record, fields):
    """Name actual empty cells; do not turn an unknown into an adverse conclusion."""
    return [label for field, label in fields.items() if not record[field]]


def deal_period(value, as_of):
    """Keep uncertain and future dates out of both recent and definitely older groups."""
    if is_recent(value, as_of):
        return "recent"
    if value:
        earliest, latest = date_bounds(value)
        if latest < two_years_before(as_of):
            return "older"
    return "undetermined"


def matching_evidence(evidence, record, fields):
    """Cite current exact field values; conflicting historical claims stay in Sources."""
    record_id = record.get("project_id", record.get("deal_id"))
    return [item["evidence_id"] for item in evidence
            if item["record_id"] == record_id and item["field"] in fields
            and item["value"] == record[item["field"]]]


def backer_groups(projects, evidence):
    """Group identical recorded sets without pairing names with unassigned types."""
    groups = []
    for project in projects:
        key = (project["owners_backers"], project["backer_types"])
        group = next((item for item in groups if (item["names"], item["types"]) == key), None)
        if group is None:
            group = {"names": key[0], "types": key[1], "project_ids": [], "evidence_ids": []}
            groups.append(group)
        group["project_ids"].append(project["project_id"])
        group["evidence_ids"].extend(matching_evidence(
            evidence, project, ["owners_backers", "backer_types"]))
    return groups


def build_company_brief(company, tables, as_of):
    """Select exact operators and parties, with explicit project-link context."""
    index = company_index(tables["companies"])
    company_id = company["company_id"]
    projects = []
    for project in tables["projects"]:
        operators = split_values(project["developer_operator"])
        if any(index.get(name) == company_id for name in operators):
            projects.append(project)
    project_ids = {project["project_id"] for project in projects}
    transactions = {"recent": [], "older": [], "undetermined": []}
    deals = []
    for deal in sorted(tables["deals"], key=lambda row: row["date"], reverse=True):
        parties = deal_parties(deal)
        direct = any(index.get(name) == company_id for name in parties)
        linked = sorted(project_ids.intersection(split_values(deal["project_ids"])))
        if not direct and not linked:
            continue
        counterparties = [name for name in parties if index.get(name) != company_id]
        item = {"record": deal, "counterparties": counterparties,
                "association": "Named deal party" if direct else "Linked project only: " + ", ".join(linked)}
        transactions[deal_period(deal["date"], as_of)].append(item)
        deals.append(deal)
    record_ids = project_ids | {deal["deal_id"] for deal in deals}
    evidence = [item for item in tables["evidence"] if item["record_id"] in record_ids]
    gaps, caveats = [], []
    for record in projects + deals:
        record_id = record.get("project_id", record.get("deal_id"))
        fields = PROJECT_GAP_FIELDS if "project_id" in record else DEAL_GAP_FIELDS
        missing = blank_fields(record, fields)
        if missing:
            gaps.append({"record_id": record_id, "fields": missing})
        if record["notes"]:
            caveats.append({"record_id": record_id, "text": record["notes"]})
    sources = []
    for url in sorted({item["source_url"] for item in evidence}):
        items = [item for item in evidence if item["source_url"] == url]
        sources.append({"url": url, "name": items[0]["source_name"],
                        "dates": sorted({item["accessed_date"] for item in items}),
                        "evidence": items})
    checked = sorted({item["accessed_date"] for item in evidence
                      if item["check_status"] in {"verified", "fuzzy"}})
    return {"company": company, "as_of": as_of.isoformat(),
            "window_start": two_years_before(as_of).isoformat(), "projects": projects,
            "backers": backer_groups(projects, evidence), "deals": transactions,
            "gaps": gaps, "caveats": caveats, "sources": sources, "checked_on": checked,
            "evidence": evidence}


def build_company_briefs(tables, as_of):
    """Use the same snapshot model for the local page and Markdown exports."""
    return [build_company_brief(company, tables, as_of) for company in tables["companies"]]


def markdown_text(value):
    """Keep stored punctuation visible while preventing Markdown/HTML injection."""
    text = str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    for character in ("\\", "`", "*", "_", "[", "]", "|", "#"):
        text = text.replace(character, "\\" + character)
    return text.replace("\n", " ")


def cited_ids(ids):
    """Use local evidence anchors so references work offline as well as online."""
    return " ".join(f"[{item}](#{item.lower()})" for item in ids)


def render_markdown(brief):
    """Write all caveats and evidence, including older and uncertain-date deals."""
    company = brief["company"]
    lines = [f"# {markdown_text(company['canonical_name'])} — Company brief", "",
             f"Build as of {brief['as_of']}. Sources checked on {', '.join(brief['checked_on']) or 'unreported'}.",
             SOURCE_DATE_NOTE, "", "## What it runs or develops", "",
             "Only projects naming this developer/operator in the dataset; not a complete portfolio.", ""]
    for project in brief["projects"]:
        capacity = (project["capacity_mw"] + " MW · " + project["capacity_mw_type"]
                    if project["capacity_mw"] else "capacity unreported")
        place = ", ".join(filter(None, [project["city"], project["province"]])) or "location unreported"
        lines.append(f"- **{project['project_id']} · {markdown_text(project['name'])}**: "
                     f"{markdown_text(project['status'] or 'status unreported')}; {markdown_text(capacity)}; "
                     f"{markdown_text(place)} · {project['geo_precision'] or 'unreported'} precision. "
                     + cited_ids(matching_evidence(brief["evidence"], project,
                                 ["name", "developer_operator", "status", "capacity_mw", "capacity_mw_type", "city", "province"])))
        if project["capacity_phase_note"]:
            lines.append("  Capacity scope: " + markdown_text(project["capacity_phase_note"]))
    if not brief["projects"]:
        lines.append("No projects name this company as developer/operator in the dataset; portfolio and project-level key fields are not established here.")
    lines.extend(["", "## Who backs it", "", BACKER_NOTE, ""])
    for group in brief["backers"]:
        lines.append(f"- {', '.join(group['project_ids'])}: {markdown_text(group['names'] or 'backers unreported')}; "
                     f"types: {markdown_text(group['types'] or 'unreported')}. {cited_ids(group['evidence_ids'])}")
    if not brief["backers"]:
        lines.append("Backers and backer types are not recorded against this company's own projects.")
    headings = {"recent": f"Deals in the last 24 months ({brief['window_start']} through {brief['as_of']}, inclusive)",
                "older": "Older deals", "undetermined": "Dates not established within either period"}
    for period, heading in headings.items():
        lines.extend(["", "## " + heading, ""])
        for item in brief["deals"][period]:
            deal = item["record"]
            amount = (deal["value_currency"] + " " + deal["value_amount"]
                      if deal["value_amount"] else "amount unreported")
            lines.append(f"- **{deal['deal_id']} · {deal['date'] or 'date unreported'}**: "
                         f"{markdown_text(deal['deal_type'])}; {markdown_text(deal['status'] or 'status unreported')}; "
                         f"{markdown_text(amount)}. Counterparty / other recorded parties: "
                         f"{markdown_text('; '.join(item['counterparties']) or 'unreported')}. {item['association']}.")
            lines.append("  " + markdown_text(deal["summary"]) + " " + cited_ids(matching_evidence(
                brief["evidence"], deal, ["date", "deal_type", "acquirer_investor", "target_counterparty", "value_amount", "status", "summary"])))
            lines.append("  Scope / caveat: " + markdown_text(deal["notes"] or "unreported"))
        if not brief["deals"][period]:
            lines.append("No recorded deals in this group.")
    lines.extend(["", "## What the sources don't say", "", "Gaps for human judgment: blank cells in this dataset, not proof that no disclosure exists.", ""])
    for gap in brief["gaps"]:
        lines.append(f"- {gap['record_id']}: {markdown_text(', '.join(gap['fields']))} unreported.")
    if not brief["gaps"]:
        lines.append("No blank key fields in the selected rows; coverage may still be incomplete.")
    lines.extend(["", "### Recorded caveats", ""])
    for caveat in brief["caveats"]:
        lines.append(f"- {caveat['record_id']}: {markdown_text(caveat['text'])}")
    lines.extend(["", "## Sources used", "", SOURCE_DATE_NOTE, ""])
    for source in brief["sources"]:
        lines.append(f"### [{markdown_text(source['name'])}](<{source['url']}>)")
        lines.extend(["", "Accessed: " + ", ".join(source["dates"]), ""])
        for item in source["evidence"]:
            lines.extend([f"<a id=\"{item['evidence_id'].lower()}\"></a>",
                          f"- {item['evidence_id']} · {item['record_id']} · {markdown_text(item['field'])}: "
                          f"{markdown_text(item['value'])} ({item['check_status']}). Quote: “{markdown_text(item['quote'])}”"])
    return "\n".join(lines) + "\n"


def write_briefs(tables, summary, out_dir):
    """Write one stable company filename without touching research inputs."""
    briefs = build_company_briefs(tables, date.fromisoformat(summary["as_of"]))
    for brief in briefs:
        path = out_dir / "briefs" / (brief["company"]["company_id"] + ".md")
        write_text(path, render_markdown(brief))
    return briefs


def main():
    """Require a consistent summary before exporting all company briefs."""
    parser = argparse.ArgumentParser(description=__doc__)
    add_output_arguments(parser)
    args = parser.parse_args()
    tables, summary = load_bundle(args.data_dir, args.out_dir / "summary.json")
    briefs = write_briefs(tables, summary, args.out_dir)
    print(f"Wrote {len(briefs)} company briefs to {args.out_dir / 'briefs'}.")


if __name__ == "__main__":
    main()
