"""Print a random project sample with complete project and linked-deal evidence."""

import argparse
import random

from scripts.common import split_values
from scripts.output_common import add_output_arguments, load_tables
from scripts.schema import COLUMNS


def evidence_lines(record_id, evidence):
    """Print every quotation, including earlier/component claims and exceptions."""
    lines = []
    for item in evidence:
        if item["record_id"] != record_id:
            continue
        lines.extend([
            f"  {item['evidence_id']} | {item['field']} = {item['value']} | {item['check_status']}",
            f"    Quote: {item['quote']}", f"    Source: {item['source_url']}",
            f"    Publisher: {item['source_name']} | Published: {item['published_date'] or '[blank]'} | Accessed: {item['accessed_date']}",
        ])
    return lines


def render_audit(tables, count=10, seed=None):
    """Sample without replacement; a seed can reproduce a user's chosen review."""
    if count < 1:
        raise ValueError("Audit count must be positive.")
    projects = tables["projects"]
    selected = random.Random(seed).sample(projects, min(count, len(projects)))
    lines = [f"Project audit: {len(selected)} of {len(projects)} projects; seed = {seed if seed is not None else 'random'}", ""]
    for project in selected:
        lines.append(f"=== {project['project_id']} — {project['name']} ===")
        for field in COLUMNS["projects"]:
            lines.append(f"{field}: {project[field] or '[blank]'}")
        lines.extend(evidence_lines(project["project_id"], tables["evidence"]))
        for deal in tables["deals"]:
            if project["project_id"] in split_values(deal["project_ids"]):
                lines.append(f"  Linked transaction: {deal['deal_id']}")
                for field in COLUMNS["deals"]:
                    lines.append(f"    {field}: {deal[field] or '[blank]'}")
                lines.extend(evidence_lines(deal["deal_id"], tables["evidence"]))
        lines.append("")
    return "\n".join(lines)


def main():
    """Print ten random projects by default, or a smaller available dataset."""
    parser = argparse.ArgumentParser(description=__doc__)
    add_output_arguments(parser)
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    print(render_audit(load_tables(args.data_dir), args.count, args.seed))


if __name__ == "__main__":
    main()
