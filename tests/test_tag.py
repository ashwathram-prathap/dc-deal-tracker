"""Check the true, false, blank, and boundary cases of all six rules."""

from datetime import date

import pytest

from scripts.tag import generate_tags, is_recent, two_years_before


AS_OF = date(2026, 11, 16)


@pytest.mark.parametrize("field,value,expected", [
    ("backer_types", "private_equity", "pe_infra_pension_backed"),
    ("backer_types", "infrastructure_fund", "pe_infra_pension_backed"),
    ("backer_types", "pension", "pe_infra_pension_backed"),
    ("backer_types", "telco", ""),
    ("backer_types", "", ""),
    ("capacity_mw", "100", "large_scale"),
    ("capacity_mw", "99.999", ""),
    ("capacity_mw", "", ""),
    ("status", "announced", "early_stage"),
    ("status", "permitting", "early_stage"),
    ("status", "operational", ""),
    ("status", "", ""),
    ("use_case", "ai_compute", "ai_focused"),
    ("use_case", "sovereign_ai", "ai_focused"),
    ("use_case", "crypto_to_ai", "ai_focused"),
    ("use_case", "enterprise", ""),
    ("use_case", "", ""),
    ("backer_types", "hyperscaler", "hyperscaler_linked"),
    ("backer_types", "colocation", ""),
    ("developer_type", "hyperscaler", "hyperscaler_linked"),
    ("developer_type", "private_equity", "pe_infra_pension_backed"),
    ("developer_type", "infrastructure_fund", "pe_infra_pension_backed"),
    ("developer_type", "pension", "pe_infra_pension_backed"),
    ("developer_type", "colocation", ""),
    ("developer_type", "", ""),
])
def test_rules(field, value, expected):
    """Only explicit field values can activate a rule."""
    assert generate_tags({field: value}, [], AS_OF) == expected


@pytest.mark.parametrize("deal_date,links,expected", [
    ("2026-11-16", "P001", "recent_transaction"),
    ("2024-11-16", "P001", "recent_transaction"),
    ("2024-11-15", "P001", ""),
    ("2026-11-17", "P001", ""),
    ("", "P001", ""),
    ("2026-10", "P001", "recent_transaction"),
    ("2026-11", "P001", ""),
    ("2025", "P001", "recent_transaction"),
    ("2024", "P001", ""),
    ("2025-01-01", "P002", ""),
    ("2025-01-01", "", ""),
    ("2025-01-01", "P001;P002", "recent_transaction"),
])
def test_recent_transaction(deal_date, links, expected):
    """Use exact links and calendar boundaries; future deals do not count."""
    deal = {"date": deal_date, "project_ids": links}
    assert generate_tags({"project_id": "P001"}, [deal], AS_OF) == expected


def test_all_blank():
    """Missing fields and missing deals produce no tags."""
    assert generate_tags({}, [], AS_OF) == ""


def test_leap_year_window():
    """24 calendar months is not a fixed number of days."""
    assert two_years_before(date(2024, 2, 29)) == date(2022, 2, 28)
    assert is_recent("2022-02-28", date(2024, 2, 29))


def test_sorted_no_duplicates():
    """Multiple qualifying types produce each rule's tag just once."""
    project = {
        "developer_type": "hyperscaler",
        "backer_types": "hyperscaler;pension;private_equity",
        "capacity_mw": "100", "status": "announced", "use_case": "ai_compute;sovereign_ai",
    }
    assert generate_tags(project, [], AS_OF) == (
        "ai_focused;early_stage;hyperscaler_linked;large_scale;pe_infra_pension_backed"
    )


def test_developer_and_backer_together():
    """A hyperscaler developer with a pension backer."""
    project = {"developer_type": "hyperscaler", "backer_types": "pension"}
    assert generate_tags(project, [], AS_OF) == "hyperscaler_linked;pe_infra_pension_backed"
    project["backer_types"] = ""
    assert generate_tags(project, [], AS_OF) == "hyperscaler_linked"
