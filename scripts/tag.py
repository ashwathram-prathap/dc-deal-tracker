"""Generate only the six written rules in HANDOFF.md section 6."""

import argparse
import calendar
from datetime import date
from pathlib import Path

from scripts.common import date_bounds, parse_number, read_csv, split_values, write_csv
from scripts.schema import DATA_DIR


def two_years_before(as_of):
    """Use 24 calendar months, with February 29 clamped to February 28."""
    year = as_of.year - 2
    day = min(as_of.day, calendar.monthrange(year, as_of.month)[1])
    return date(year, as_of.month, day)


def is_recent(value, as_of):
    """Tag a partial date only when its entire range is within the window."""
    if not value:
        return False
    try:
        earliest, latest = date_bounds(value)
    except ValueError:
        return False
    return earliest >= two_years_before(as_of) and latest <= as_of


def has_recent_deal(project_id, deals, as_of):
    """Require an explicit project link and a date in the inclusive window."""
    if not project_id:
        return False
    for deal in deals:
        if project_id in split_values(deal.get("project_ids", "")):
            if is_recent(deal.get("date", ""), as_of):
                return True
    return False


def generate_tags(project, deals, as_of):
    """Return a sorted, deterministic string; blanks never imply a fact."""
    tags = []
    backers = set(split_values(project.get("backer_types", "")))
    company_types = backers | {project.get("developer_type", "")}
    uses = set(split_values(project.get("use_case", "")))
    if company_types & {"private_equity", "infrastructure_fund", "pension"}:
        tags.append("pe_infra_pension_backed")
    if has_recent_deal(project.get("project_id", ""), deals, as_of):
        tags.append("recent_transaction")
    capacity = project.get("capacity_mw", "")
    if capacity:
        try:
            if parse_number(capacity) >= 100:
                tags.append("large_scale")
        except ValueError:
            # The validator reports malformed numbers; tagging must not crash.
            pass
    if project.get("status", "") in {"announced", "permitting"}:
        tags.append("early_stage")
    if uses & {"ai_compute", "sovereign_ai", "crypto_to_ai"}:
        tags.append("ai_focused")
    if "hyperscaler" in company_types:
        tags.append("hyperscaler_linked")
    return ";".join(sorted(tags))


def main():
    """Regenerate project tags for a stated or local-calendar as-of date."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    projects = read_csv(args.data_dir / "projects.csv", "projects")
    deals = read_csv(args.data_dir / "deals.csv", "deals")
    for project in projects:
        project["auto_tags"] = generate_tags(project, deals, args.as_of)
    write_csv(args.data_dir / "projects.csv", "projects", projects)
    print(f"Generated tags for {len(projects)} projects as of {args.as_of}.")


if __name__ == "__main__":
    main()
