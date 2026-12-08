"""Embed CSV records, summary, map geometry and vanilla UI in one local HTML file."""

import argparse
import json
from pathlib import Path
from datetime import date

from scripts.company_briefs import build_company_briefs
from scripts.company_html import render_company_html
from scripts.method import METHOD
from scripts.map_assets import MAP_ASSETS
from scripts.output_common import add_output_arguments, load_bundle, write_text
from scripts.schema import COLUMNS, ROOT


TEMPLATES = Path(__file__).parent / "templates"


def safe_json(value):
    """Prevent source text containing an HTML closing tag from ending the JSON block."""
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return text.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")


def render_site(tables, summary, boundaries):
    """Embed records and UI; the Map tab loads pinned browser libraries on demand."""
    payload = {**tables, "summary": summary, "columns": COLUMNS, "method": METHOD,
               "boundaries": boundaries, "map_assets": MAP_ASSETS}
    template = (TEMPLATES / "site.html").read_text(encoding="utf-8")
    template = template.replace("__STYLE__", (TEMPLATES / "site.css").read_text(encoding="utf-8"))
    template = template.replace("__SCRIPT__", (TEMPLATES / "site.js").read_text(encoding="utf-8"))
    briefs = build_company_briefs(tables, date.fromisoformat(summary["as_of"]))
    default = next((item for item in briefs if item["company"]["canonical_name"] == "eStruxture"), None)
    if default is None and briefs:
        default = briefs[0]
    company_html = "".join(render_company_html(item, item is default) for item in briefs)
    template = template.replace("__COMPANY_BRIEFS__", company_html)
    return template.replace("__DATA__", safe_json(payload))


def main():
    """Generate one HTML file from a consistent summary and source snapshot."""
    parser = argparse.ArgumentParser(description=__doc__)
    add_output_arguments(parser)
    parser.add_argument("--site-dir", type=Path, default=ROOT / "site")
    args = parser.parse_args()
    tables, summary = load_bundle(args.data_dir, args.out_dir / "summary.json")
    boundaries = json.loads((args.data_dir / "canada_provinces.geojson").read_text(encoding="utf-8"))
    path = args.site_dir / "index.html"
    write_text(path, render_site(tables, summary, boundaries))
    print(f"Wrote {path}; embedded data and province boundaries; Map requires CDN access.")


if __name__ == "__main__":
    main()
