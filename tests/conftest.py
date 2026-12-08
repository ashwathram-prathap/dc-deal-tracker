"""Build isolated CSV fixtures from the same schema used in production."""

from copy import deepcopy
from datetime import date

import pytest

from scripts.common import write_csv
from scripts.schema import COLUMNS, EVIDENCE_REQUIRED, ID_FIELDS
from scripts.tag import generate_tags


AS_OF = date(2026, 11, 16)


def blank_row(table):
    """Return all schema columns with blanks, as in a new research row."""
    return dict.fromkeys(COLUMNS[table], "")


def add_fixture_evidence(tables):
    """Create synthetic coverage for validator tests, never research data."""
    evidence = []
    for table in ("projects", "deals"):
        for record in tables[table]:
            for field in COLUMNS[table]:
                if field not in EVIDENCE_REQUIRED[table] or not record[field]:
                    continue
                item = blank_row("evidence")
                item.update({
                    "evidence_id": f"E{len(evidence) + 1:04d}",
                    "record_id": record[ID_FIELDS[table]],
                    "field": field, "value": record[field],
                    "source_url": "https://example.com/fixture-release",
                    "source_name": "Synthetic test fixture",
                    "source_type": "press_release",
                    "published_date": "2024-01",
                    "quote": "Synthetic fixture text, not a real project claim.",
                    "accessed_date": "2026-11-16", "check_status": "unchecked",
                })
                evidence.append(item)
    tables["evidence"] = evidence


@pytest.fixture
def clean_tables():
    """Supply a project, linked deal, and complete synthetic evidence."""
    project = blank_row("projects")
    project.update({
        "project_id": "P001", "name": "Fixture Centre", "province": "ON",
        "city": "Toronto", "status": "operational", "capacity_mw": "10.25",
        "capacity_mw_type": "it_load", "announced_date": "2023",
        "last_verified": "2026-11-16", "lat": "43.65", "lon": "-79.38",
        "geo_precision": "city", "investment_amount": "10000000",
        "investment_currency": "CAD",
    })
    deal = blank_row("deals")
    deal.update({
        "deal_id": "D001", "date": "2024-01", "deal_type": "partnership",
        "project_ids": "P001", "status": "announced",
        "value_amount": "100", "value_currency": "USD",
    })
    project["auto_tags"] = generate_tags(project, [deal], AS_OF)
    tables = {"projects": [project], "deals": [deal], "evidence": [], "companies": []}
    add_fixture_evidence(tables)
    return tables


@pytest.fixture
def save_tables(tmp_path):
    """Write each test to a private directory so tests cannot alter data/."""
    def save(tables):
        """Save a full fixture dataset and return its location."""
        for table in COLUMNS:
            write_csv(tmp_path / f"{table}.csv", table, deepcopy(tables[table]))
        return tmp_path
    return save
