"""Render a short deal-focused brief entirely from the computed summary."""

import argparse

from scripts.output_common import add_output_arguments, load_bundle, write_text


def render_brief(summary):
    """Leave the author's interpretation empty rather than generating opinions."""
    counts = summary["counts"]
    percent = summary["evidence"]["verified_percent"]
    verified = "N/A" if percent is None else f"{percent:.2f}%"
    lines = [
        "# Canadian Data Centre Deal Activity", "", f"As of {summary['as_of']}", "",
        f"Coverage: {counts['projects']} projects across {counts['provinces']} provinces; {counts['deals']} transactions; {counts['evidence_rows']} evidence rows, {verified} automatically verified.", "",
    ]
    for index, item in enumerate(summary["observations"], 1):
        lines.append(f"{index}. {item['text']}")
    lines.extend([
        "", "## My read (Ashwathram to write)", "", "- ", "- ", "- ", "",
        "Method: all figures are computed in [summary.json](summary.json) from the sourced project, deal and evidence CSVs. This is a researched sample. Backer roles and transaction scopes differ; no transaction values, currencies or MW types are combined. Verification checks text in dated snapshots, not current facts. Public sources only; not investment advice.", "",
    ])
    return "\n".join(lines)


def main():
    """Check snapshot consistency, then write the one-page Markdown brief."""
    parser = argparse.ArgumentParser(description=__doc__)
    add_output_arguments(parser)
    args = parser.parse_args()
    tables, summary = load_bundle(args.data_dir, args.out_dir / "summary.json")
    path = args.out_dir / "brief.md"
    write_text(path, render_brief(summary))
    print(f"Wrote {path}.")


if __name__ == "__main__":
    main()
