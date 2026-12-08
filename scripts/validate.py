"""Reject structural mistakes and factual cells without matching evidence."""

import argparse
import csv
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from scripts.common import date_bounds, parse_number, read_csv, split_values
from scripts.companies import mapping_problems
from scripts.schema import (
    AMOUNT_CURRENCIES, CANONICAL_NAME_FIELDS, COLUMNS, DATA_DIR, DATE_FIELDS, ENUMS,
    EVIDENCE_REQUIRED, FULL_DATE_FIELDS, ID_FIELDS, ID_PATTERNS,
    MULTI_VALUE_FIELDS, NAME_ALIASES, POSITIVE_NUMBER_FIELDS, REQUIRED_EVIDENCE_METADATA,
)
from scripts.tag import generate_tags


def add_error(errors, table, row, field, problem):
    """Keep every error in the same file, row, column, problem format."""
    errors.append(f"{table}.csv: row {row}, column {field}: {problem}")


def check_ids(rows, table, errors):
    """Check identifier syntax and uniqueness within a table."""
    field = ID_FIELDS[table]
    seen = set()
    for number, row in enumerate(rows, start=2):
        value = row[field]
        if re.fullmatch(ID_PATTERNS[table], value) is None:
            add_error(errors, table, number, field, "invalid identifier")
        if value in seen:
            add_error(errors, table, number, field, "duplicate identifier")
        seen.add(value)


def check_types(row, table, number, errors):
    """Check dates, enums and positive reported amounts without coercion."""
    for field, allowed in ENUMS[table].items():
        if not row[field]:
            continue
        values = [row[field]]
        if field in MULTI_VALUE_FIELDS:
            values = split_values(row[field])
        if any(value not in allowed for value in values):
            add_error(errors, table, number, field, "contains an invalid enum value")
        elif len(values) != len(set(values)):
            add_error(errors, table, number, field, "contains a repeated value")
    for field in DATE_FIELDS[table]:
        if row[field]:
            try:
                date_bounds(row[field], full_date=field in FULL_DATE_FIELDS)
            except ValueError:
                add_error(errors, table, number, field, "invalid date or precision")
    for field in POSITIVE_NUMBER_FIELDS[table]:
        if row[field]:
            try:
                if parse_number(row[field]) <= 0:
                    raise ValueError("not positive")
            except ValueError:
                add_error(errors, table, number, field, "must be a finite positive number")
    for amount, currency in AMOUNT_CURRENCIES[table].items():
        if row[amount] and not row[currency]:
            add_error(errors, table, number, currency, f"required when {amount} is present")
        if row[currency] and re.fullmatch(r"[A-Z]{3}", row[currency]) is None:
            add_error(errors, table, number, currency, "must be a three-letter currency code")


def check_canonical_names(row, table, number, errors):
    """Keep approved entity aliases consistent without altering source quotations."""
    fields = CANONICAL_NAME_FIELDS.get(table, set())
    if table == "evidence":
        name_fields = set().union(*CANONICAL_NAME_FIELDS.values())
        fields = {"value"} if row["field"] in name_fields else set()
    for field in sorted(fields):
        for alias, canonical in NAME_ALIASES.items():
            if alias in row[field]:
                add_error(errors, table, number, field, f"use canonical name {canonical!r}")


def check_coordinates(project, number, errors):
    """Allow negative longitudes, but reject incomplete or impossible pairs."""
    if not project["lat"] and not project["lon"]:
        add_error(errors, "projects", number, "lat/lon", "coordinates required for a map marker")
    if bool(project["lat"]) != bool(project["lon"]):
        add_error(errors, "projects", number, "lat/lon", "coordinates must be a pair")
    for field, limit in (("lat", 90), ("lon", 180)):
        if project[field]:
            try:
                coordinate = parse_number(project[field])
                if coordinate < -limit or coordinate > limit:
                    raise ValueError("out of range")
            except ValueError:
                add_error(errors, "projects", number, field, "invalid coordinate")
    if project["lat"] and project["lon"] and not project["geo_precision"]:
        add_error(errors, "projects", number, "geo_precision", "required with coordinates")
    if project["geo_precision"] == "province" and not project["province"]:
        add_error(errors, "projects", number, "province", "required for province precision")


def check_projects(projects, deals, as_of, errors):
    """Check field dependencies and compare tags with the written rules."""
    for number, project in enumerate(projects, start=2):
        if project["capacity_mw"] and not project["capacity_mw_type"]:
            add_error(errors, "projects", number, "capacity_mw_type", "required with capacity_mw")
        note = project["analyst_note"]
        if note and not note.startswith("DRAFT:"):
            add_error(errors, "projects", number, "analyst_note", "must start with DRAFT:")
        expected = generate_tags(project, deals, as_of)
        if project["auto_tags"] != expected:
            add_error(errors, "projects", number, "auto_tags", f"stale tags; expected {expected!r}")
        check_coordinates(project, number, errors)


def check_deal_links(deals, project_ids, errors):
    """Require every explicit deal link to refer to an existing project."""
    for number, deal in enumerate(deals, start=2):
        for project_id in split_values(deal["project_ids"]):
            if project_id not in project_ids:
                add_error(errors, "deals", number, "project_ids", f"unknown project {project_id!r}")


def valid_source_url(value):
    """Require an HTTP(S) page URL, not a publisher homepage or credentials."""
    try:
        url = urlsplit(value)
        return (url.scheme in {"http", "https"} and bool(url.hostname)
                and url.username is None and not re.search(r"\s", value)
                and (url.path not in {"", "/"} or bool(url.query)))
    except ValueError:
        return False


def check_evidence(evidence, records, errors):
    """Check the evidence ledger; quote truth still requires human judgment."""
    for number, item in enumerate(evidence, start=2):
        for field in sorted(REQUIRED_EVIDENCE_METADATA):
            if not item[field].strip():
                add_error(errors, "evidence", number, field, "must not be blank")
        if item["source_url"] and not valid_source_url(item["source_url"]):
            add_error(errors, "evidence", number, "source_url", "must be an exact HTTP(S) page URL")
        if len(item["quote"].split()) > 40:
            add_error(errors, "evidence", number, "quote", "exceeds 40 words")
        record = records.get(item["record_id"])
        if record is None:
            if item["record_id"]:
                add_error(errors, "evidence", number, "record_id", "unknown record")
            continue
        table, row = record
        field = item["field"]
        if field not in EVIDENCE_REQUIRED[table]:
            if field:
                add_error(errors, "evidence", number, "field", "not an evidence-required field for this record")
            continue
        if not row[field]:
            add_error(errors, "evidence", number, "field", "supported cell is blank")
        elif item["value"] and item["value"] != row[field] and not row["notes"]:
            add_error(errors, "evidence", number, "value", "differs from recorded value; conflicts require notes")


def check_coverage(tables, errors):
    """A citation to the wrong value must not satisfy coverage."""
    supported = set()
    for item in tables["evidence"]:
        supported.add((item["record_id"], item["field"], item["value"]))
    for table in ("projects", "deals"):
        for number, row in enumerate(tables[table], start=2):
            record_id = row[ID_FIELDS[table]]
            for field in COLUMNS[table]:
                if field in EVIDENCE_REQUIRED[table] and row[field]:
                    if (record_id, field, row[field]) not in supported:
                        add_error(errors, table, number, field, "missing evidence for this exact value")


def validate_data(data_dir=DATA_DIR, as_of=None):
    """Return all actionable errors; clean and empty datasets return []."""
    if as_of is None:
        as_of = date.today()
    tables = {}
    errors = []
    for table in COLUMNS:
        try:
            tables[table] = read_csv(data_dir / f"{table}.csv", table)
        except (OSError, ValueError, csv.Error) as error:
            add_error(errors, table, 1, "header/file", str(error))
    # Cross-table diagnostics are misleading until every file can be read.
    if errors:
        return errors
    records = {}
    for table, rows in tables.items():
        check_ids(rows, table, errors)
        for number, row in enumerate(rows, start=2):
            check_types(row, table, number, errors)
            check_canonical_names(row, table, number, errors)
            if table in ("projects", "deals"):
                records[row[ID_FIELDS[table]]] = (table, row)
    for problem in mapping_problems(tables):
        add_error(errors, *problem)
    check_projects(tables["projects"], tables["deals"], as_of, errors)
    project_ids = {project["project_id"] for project in tables["projects"]}
    check_deal_links(tables["deals"], project_ids, errors)
    check_evidence(tables["evidence"], records, errors)
    check_coverage(tables, errors)
    return errors


def main():
    """Print a readable list and use the exit code to stop failed builds."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    errors = validate_data(args.data_dir, args.as_of)
    if errors:
        for error in errors:
            print(error)
        print(f"Validation failed: {len(errors)} error(s).")
        raise SystemExit(1)
    print("Validation passed: schema, values, links, evidence coverage, and tags.")


if __name__ == "__main__":
    main()
