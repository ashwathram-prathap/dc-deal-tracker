"""Share output inputs, provenance checks and plain formatting helpers."""

import hashlib
import json
from pathlib import Path

from scripts.common import read_csv
from scripts.schema import COLUMNS, DATA_DIR, ROOT


def add_output_arguments(parser):
    """Let tests and clean-copy builds use private input/output directories."""
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "out")


def load_tables(data_dir):
    """Read each CSV using the shared schema without changing its values."""
    tables = {}
    for table in COLUMNS:
        tables[table] = read_csv(data_dir / f"{table}.csv", table)
    return tables


def input_hashes(data_dir):
    """Identify exact source bytes so stale summaries cannot be exported."""
    hashes = {}
    for table in COLUMNS:
        filename = f"{table}.csv"
        hashes[filename] = hashlib.sha256((data_dir / filename).read_bytes()).hexdigest()
    return hashes


def load_bundle(data_dir, summary_path):
    """Require the summary and record-level data to describe the same snapshot."""
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if summary.get("input_sha256") != input_hashes(data_dir):
        raise ValueError("CSV inputs changed after summary.json; run make build again.")
    return load_tables(data_dir), summary


def write_text(path, text):
    """Replace an output only after its complete contents have been written."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def display_label(value):
    """Keep raw categories recognizable while making labels readable."""
    return value.replace("_", " ") if value else "Unreported"


def summary_rows(summary):
    """Flatten computed totals for Excel without calculating them a second time."""
    rows = [["As of", summary["as_of"], "Build date; source access dates remain separate."]]
    for key, value in summary["counts"].items():
        rows.append([display_label(key), value, "Full dataset"])
    for section in ("by_province", "by_status", "by_backer_type", "by_use_case", "by_geo_precision"):
        for label, count in summary["projects"][section].items():
            rows.append(["Projects / " + display_label(section) + " / " + display_label(label), count, "Multi-value categories can overlap."])
    for kind, item in summary["capacity_mw"].items():
        rows.append(["Reported MW / " + kind, item["total"], "MW · " + kind + "; mixed phases/statuses, not installed capacity."])
        rows.append(["Projects reporting MW / " + kind, item["projects"], "Project count"])
    for section in ("by_year", "by_type", "by_status"):
        for label, count in summary["deals"][section].items():
            rows.append(["Deals / " + display_label(section) + " / " + display_label(label), count, "Counts transactions, not announcements plus closings."])
    for tag, count in summary["tags"].items():
        rows.append(["Project tag / " + tag, count, "Written rule at the as-of date."])
    rows.append(["Evidence verified (%)", summary["evidence"]["verified_percent"], "Normalized text matches; not certification of claims."])
    for item in summary["observations"]:
        rows.append(["Deal observation", item["text"], item["basis"]])
    return rows
