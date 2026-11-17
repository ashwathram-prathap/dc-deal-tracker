"""Embed CSV records, summary, map geometry and vanilla UI in one local HTML file."""

import argparse
import json
from pathlib import Path

from scripts.method import METHOD
from scripts.map_assets import MAP_ASSETS
from scripts.output_common import add_output_arguments, load_bundle, write_text
from scripts.schema import COLUMNS, ROOT


TEMPLATES = Path(__file__).parent / "templates"


def safe_json(value):
    """Prevent source text containing an HTML closing tag from ending the JSON block."""
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return text.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")


def render_site(tables, summary, outline):
    """Embed records and UI; the Map tab loads pinned browser libraries on demand."""
    payload = {**tables, "summary": summary, "columns": COLUMNS, "method": METHOD,
               "outline": outline, "map_assets": MAP_ASSETS}
    template = (TEMPLATES / "site.html").read_text(encoding="utf-8")
    template = template.replace("__STYLE__", (TEMPLATES / "site.css").read_text(encoding="utf-8"))
    template = template.replace("__SCRIPT__", (TEMPLATES / "site.js").read_text(encoding="utf-8"))
    return template.replace("__DATA__", safe_json(payload))


def main():
    """Generate one HTML file from a consistent summary and source snapshot."""
    parser = argparse.ArgumentParser(description=__doc__)
    add_output_arguments(parser)
    parser.add_argument("--site-dir", type=Path, default=ROOT / "site")
    args = parser.parse_args()
    tables, summary = load_bundle(args.data_dir, args.out_dir / "summary.json")
    outline = json.loads((args.data_dir / "canada_outline.json").read_text(encoding="utf-8"))
    path = args.site_dir / "index.html"
    write_text(path, render_site(tables, summary, outline))
    print(f"Wrote {path}; embedded data and outline; Map requires CDN access.")


if __name__ == "__main__":
    main()
