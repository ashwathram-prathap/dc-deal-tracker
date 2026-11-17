"""Compute all published aggregate figures from the three source CSVs."""

import argparse
import json
from collections import Counter
from datetime import date
from decimal import Decimal

from scripts.common import parse_number, split_values
from scripts.output_common import add_output_arguments, input_hashes, load_tables, write_text
from scripts.schema import AUTO_TAGS
from scripts.tag import is_recent, two_years_before
from scripts.validate import validate_data


FINANCING_TYPES = {"debt_financing", "project_financing", "equity_raise"}


def count_values(rows, field, multiple=False):
    """Count blanks explicitly and allow a row in several declared categories."""
    counts = Counter()
    for row in rows:
        values = split_values(row[field]) if multiple else [row[field]]
        if not values or values == [""]:
            values = ["unreported"]
        for value in values:
            counts[value] += 1
    return dict(sorted(counts.items()))


def power_totals(projects):
    """Sum reported decimals within each type, never across power types."""
    result = {}
    for kind in ("it_load", "grid_power", "unspecified"):
        total = Decimal("0")
        count = 0
        for project in projects:
            if project["capacity_mw"] and project["capacity_mw_type"] == kind:
                total += parse_number(project["capacity_mw"])
                count += 1
        result[kind] = {"total": format(total, "f"), "projects": count}
    return result


def backer_associations(projects):
    """Count named associations without inferring ownership or merging aliases."""
    owners = {}
    for project in projects:
        for name in split_values(project["owners_backers"]):
            owners.setdefault(name, []).append(project["project_id"])
    result = []
    for name, ids in owners.items():
        result.append({"name": name, "projects": len(ids), "project_ids": sorted(ids)})
    return sorted(result, key=lambda item: (-item["projects"], item["name"]))


def activity_counts(projects, deals, as_of):
    """Keep acquisition, financing and recency measures separate and traceable."""
    acquisitions = []
    financings = []
    recapitalizations = []
    recent = []
    for deal in deals:
        if deal["deal_type"] == "acquisition":
            acquisitions.append(deal)
        if deal["deal_type"] in FINANCING_TYPES:
            financings.append(deal)
        if deal["deal_type"] == "recapitalization":
            recapitalizations.append(deal)
        if is_recent(deal["date"], as_of):
            recent.append(deal)
    recent_projects = set()
    for deal in recent:
        recent_projects.update(split_values(deal["project_ids"]))
    return {
        "acquisitions": len(acquisitions),
        "acquisition_statuses": count_values(acquisitions, "status"),
        "acquisition_ids": [row["deal_id"] for row in acquisitions],
        "financings": len(financings),
        "financing_types": count_values(financings, "deal_type"),
        "financing_values_disclosed": sum(bool(row["value_amount"] and row["value_currency"]) for row in financings),
        "financing_ids": [row["deal_id"] for row in financings],
        "recapitalizations": len(recapitalizations),
        "recapitalization_ids": [row["deal_id"] for row in recapitalizations],
        "recent_deals": len(recent),
        "recent_deal_ids": [row["deal_id"] for row in recent],
        "recent_project_ids": sorted(recent_projects),
        "recent_projects": len(recent_projects),
        "window_start": two_years_before(as_of).isoformat(),
        "backer_associations": backer_associations(projects),
    }


def deal_observations(summary):
    """Write five neutral deal observations using only computed summary values."""
    activity = summary["deal_activity"]
    statuses = activity["acquisition_statuses"]
    financing_types = activity["financing_types"]
    debt = financing_types.get("debt_financing", 0) + financing_types.get("project_financing", 0)
    equity = financing_types.get("equity_raise", 0)
    equity_label = "equity raise" if equity == 1 else "equity raises"
    observations = [
        {"text": f"The dataset records {activity['acquisitions']} acquisitions: {statuses.get('closed', 0)} are marked closed, {statuses.get('announced', 0)} announced and {statuses.get('terminated', 0)} terminated; separately classified recapitalizations total {activity['recapitalizations']}.", "basis": "Deals: acquisition rows and their sourced statuses; recapitalization rows counted separately."},
        {"text": f"There are {debt} debt/project financings and {equity} {equity_label}; {activity['financing_values_disclosed']} of these {activity['financings']} transactions disclose both an amount and a currency.", "basis": "Deals: financing types, value_amount and value_currency; amounts are not summed."},
        {"text": f"From {activity['window_start']} through {summary['as_of']}, {activity['recent_deals']} transactions were announced and linked to {activity['recent_projects']} distinct tracked projects.", "basis": "Deals: announcement dates and deduplicated project_ids; complete partial-date ranges only."},
        {"text": f"The PE/infrastructure/pension rule tags {summary['tags']['pe_infra_pension_backed']} of {summary['counts']['projects']} projects based on a recorded developer or backer classification.", "basis": "Projects: developer_type, backer_types and the written tag rule; not an ownership percentage."},
    ]
    leading = activity["backer_associations"][:3]
    if leading:
        labels = []
        for item in leading:
            labels.append(f"{item['name']} ({item['projects']} projects)")
        text = "Recorded owner/backer names include " + ", ".join(labels) + "; these associations can describe parents, equity investors or lenders."
    else:
        text = "No owner/backer names are disclosed in the tracked project rows."
    observations.append({"text": text, "basis": "Projects: owners_backers, split on semicolons; exact names retained and no legal title inferred."})
    return observations


def build_summary(tables, as_of):
    """Produce one dictionary that every output can read without recounting it."""
    projects, deals, evidence = tables["projects"], tables["deals"], tables["evidence"]
    linked = set()
    for deal in deals:
        linked.update(split_values(deal["project_ids"]))
    statuses = count_values(evidence, "check_status")
    verified = statuses.get("verified", 0)
    tags = dict.fromkeys(sorted(AUTO_TAGS), 0)
    for project in projects:
        for tag in split_values(project["auto_tags"]):
            tags[tag] += 1
    summary = {
        "as_of": as_of.isoformat(),
        "counts": {
            "projects": len(projects), "deals": len(deals), "evidence_rows": len(evidence),
            "provinces": len({row["province"] for row in projects if row["province"]}),
            "mapped_projects": sum(bool(row["lat"] and row["lon"]) for row in projects),
            "projects_with_reported_mw": sum(bool(row["capacity_mw"]) for row in projects),
            "projects_with_disclosed_investment": sum(bool(row["investment_amount"] and row["investment_currency"]) for row in projects),
            "projects_with_recorded_backers": sum(bool(row["owners_backers"]) for row in projects),
            "deals_with_disclosed_value": sum(bool(row["value_amount"] and row["value_currency"]) for row in deals),
            "linked_deals": sum(bool(row["project_ids"]) for row in deals), "linked_projects": len(linked),
            "manual_check_rows": len(evidence) - verified,
        },
        "projects": {
            "by_province": count_values(projects, "province"),
            "by_status": count_values(projects, "status"),
            "by_backer_type": count_values(projects, "backer_types", True),
            "by_use_case": count_values(projects, "use_case", True),
            "by_geo_precision": count_values(projects, "geo_precision"),
        },
        "capacity_mw": power_totals(projects),
        "deals": {
            "by_year": dict(sorted(Counter(row["date"][:4] or "unreported" for row in deals).items())),
            "by_type": count_values(deals, "deal_type"), "by_status": count_values(deals, "status"),
        },
        "tags": tags,
        "evidence": {
            "by_status": statuses,
            "verified_percent": 100 * verified / len(evidence) if evidence else None,
            "source_urls": len({row["source_url"] for row in evidence}),
            "distinct_quotes": len({(row["source_url"], row["quote"]) for row in evidence}),
            "accessed_dates": sorted({row["accessed_date"] for row in evidence if row["accessed_date"]}),
        },
        "deal_activity": activity_counts(projects, deals, as_of),
    }
    summary["observations"] = deal_observations(summary)
    return summary


def write_summary(data_dir, path, as_of):
    """Fail on invalid/stale inputs before replacing the aggregate snapshot."""
    errors = validate_data(data_dir, as_of)
    if errors:
        raise ValueError("Cannot build from invalid data:\n" + "\n".join(errors))
    summary = build_summary(load_tables(data_dir), as_of)
    summary["input_sha256"] = input_hashes(data_dir)
    write_text(path, json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    return summary


def main():
    """Compute a summary for today's date or an explicit reproducible date."""
    parser = argparse.ArgumentParser(description=__doc__)
    add_output_arguments(parser)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    path = args.out_dir / "summary.json"
    summary = write_summary(args.data_dir, path, args.as_of)
    print(f"Wrote {path}: {summary['counts']['projects']} projects, {summary['counts']['deals']} deals.")


if __name__ == "__main__":
    main()
