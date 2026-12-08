"""Check entity routing, honest gaps, date boundaries and export fidelity offline."""

from copy import deepcopy
from datetime import date
import json
import subprocess
import sys

import pytest
from bs4 import BeautifulSoup

from scripts.common import write_csv
from scripts.companies import company_index, mapping_problems
from scripts.company_briefs import build_company_briefs, deal_period, render_markdown
from scripts.company_html import render_company_html
from scripts.output_common import load_bundle, load_tables
from scripts.schema import ROOT
from scripts.summary import write_summary
from scripts.validate import validate_data
from tests.conftest import AS_OF, add_fixture_evidence


@pytest.fixture
def company_tables(clean_tables):
    """Use aliases, an unknown investor and an older deal without real research."""
    tables = clean_tables
    tables["companies"] = [{"company_id": "C001", "canonical_name": "Fixture Co", "aliases": "Fixture Co;Old Fixture"}]
    tables["projects"][0]["developer_operator"] = "Fixture Co"
    tables["deals"][0]["target_counterparty"] = "Old Fixture"
    tables["projects"][0]["notes"] = "A project scope caveat."
    tables["deals"][0]["notes"] = "An amount ceiling, not drawn cash."
    add_fixture_evidence(tables)
    return tables


def test_company_aliases_have_coverage_without_new_evidence(company_tables, save_tables):
    """Aliases route exact existing strings and need no new business-fact evidence."""
    assert company_index(company_tables["companies"])["Old Fixture"] == "C001"
    assert validate_data(save_tables(company_tables), AS_OF) == []
    assert not any(item["record_id"].startswith("C") for item in company_tables["evidence"])


@pytest.mark.parametrize("table,field", [("projects", "developer_operator"),
                                         ("deals", "acquirer_investor"), ("deals", "target_counterparty")])
def test_unmapped_operators_and_new_parties_fail(company_tables, save_tables, table, field):
    """An unmapped operator cannot vanish even when absent from all project rows."""
    company_tables[table][0][field] = "Unmapped operator"
    add_fixture_evidence(company_tables)
    errors = validate_data(save_tables(company_tables), AS_OF)
    assert any(field in error and "unmapped company" in error for error in errors)


@pytest.mark.parametrize("change,expected", [
    ({"aliases": "Fixture Co;Old Fixture;Invented name"}, "not an exact recorded"),
    ({"aliases": "Fixture Co;Old Fixture;Fixture Co"}, "ambiguous or repeated"),
    ({"canonical_name": "Guessed company"}, "must be a non-empty recorded alias"),
    ({"company_id": "../../escape"}, "invalid identifier"),
])
def test_bad_company_registry_is_rejected(company_tables, save_tables, change, expected):
    """Reject guesses, ambiguous mappings and unsafe export filenames."""
    company_tables["companies"][0].update(change)
    assert any(expected in error for error in validate_data(save_tables(company_tables), AS_OF))


def test_alias_cannot_belong_to_two_companies(company_tables, save_tables):
    """Separate IDs cannot claim the same exact operator."""
    company_tables["companies"].append({"company_id": "C002", "canonical_name": "Fixture Co", "aliases": "Fixture Co"})
    assert any("ambiguous" in error for error in validate_data(save_tables(company_tables), AS_OF))


def test_gaps_and_notes_come_from_blank_cells_only(company_tables):
    """Reported values suppress their gaps; source notes are copied without opinion."""
    brief = build_company_briefs(company_tables, AS_OF)[0]
    gaps = {gap["record_id"]: gap["fields"] for gap in brief["gaps"]}
    assert gaps["P001"] == ["backers", "backer types", "expected_online"]
    assert gaps["D001"] == ["investor / acquirer"]
    assert brief["caveats"] == [{"record_id": "P001", "text": "A project scope caveat."},
                                {"record_id": "D001", "text": "An amount ceiling, not drawn cash."}]
    company_tables["projects"][0].update(capacity_mw="", status="", investment_amount="")
    gaps = build_company_briefs(company_tables, AS_OF)[0]["gaps"][0]["fields"]
    assert gaps == ["capacity", "status", "backers", "backer types", "investment", "expected_online"]


@pytest.mark.parametrize("value,expected", [
    ("2024-11-30", "recent"), ("2024-11-29", "older"), ("2026-11-30", "recent"),
    ("2026-12-01", "undetermined"), ("2024-11", "undetermined"), ("2024", "undetermined"),
    ("2024-10", "older"), ("2024-12", "recent"), ("2025", "recent"),
    ("2026", "undetermined"), ("", "undetermined"),
])
def test_24_month_groups(value, expected):
    """No invented day may move a partial or future date into a definite group."""
    assert deal_period(value, date(2026, 11, 30)) == expected


def test_leap_day_window():
    """Twenty-four calendar months is not a fixed number of days."""
    assert deal_period("2022-02-28", date(2024, 2, 29)) == "recent"
    assert deal_period("2022-02-27", date(2024, 2, 29)) == "older"


def test_direct_and_link_only_deals_do_not_duplicate_or_imply_ownership(company_tables):
    """A historical operator gets its deal, not the current operator's project."""
    tables = company_tables
    tables["companies"].append({"company_id": "C002", "canonical_name": "Historical Co", "aliases": "Historical Co"})
    tables["deals"][0]["acquirer_investor"] = "Historical Co"
    second = deepcopy(tables["deals"][0])
    second.update(deal_id="D002", target_counterparty="Historical Co", acquirer_investor="")
    tables["deals"].append(second)
    add_fixture_evidence(tables)
    first, historical = build_company_briefs(tables, AS_OF)
    assert len(first["deals"]["older"]) == 2
    assert first["deals"]["older"][0]["association"] == "Named deal party"
    assert first["deals"]["older"][1]["association"] == "Linked project only: P001"
    assert first["deals"]["older"][0]["counterparties"] == ["Historical Co"]
    assert historical["projects"] == []
    assert historical["backers"] == []
    assert len(historical["deals"]["older"]) == 2


def test_backer_groups_do_not_pair_names_and_types(company_tables):
    """A set of two names and one type is displayed as a set, not guessed roles."""
    project = company_tables["projects"][0]
    project.update(owners_backers="First Backer;Second Backer", backer_types="pension")
    second = deepcopy(project)
    second["project_id"] = "P002"
    company_tables["projects"].append(second)
    add_fixture_evidence(company_tables)
    brief = build_company_briefs(company_tables, AS_OF)[0]
    assert len(brief["backers"]) == 1
    assert brief["backers"][0]["names"] == "First Backer;Second Backer"
    assert brief["backers"][0]["types"] == "pension"
    assert brief["backers"][0]["project_ids"] == ["P001", "P002"]
    assert len(brief["backers"][0]["evidence_ids"]) == 4


def test_company_build_in_clean_directory(company_tables, save_tables, tmp_path):
    """Run the real CLI from fresh inputs and preserve raw numbers, sources and notes."""
    folder = save_tables(company_tables)
    out = tmp_path / "new-output"
    summary = write_summary(folder, out / "summary.json", AS_OF)
    result = subprocess.run([sys.executable, "-m", "scripts.company_briefs", "--data-dir", str(folder),
                             "--out-dir", str(out)], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    expected = render_markdown(build_company_briefs(company_tables, AS_OF)[0])
    assert (out / "briefs" / "C001.md").read_text() == expected
    assert "USD 100" in expected and "10.25 MW" in expected
    assert "An amount ceiling, not drawn cash." in expected
    assert "https://example.com/fixture-release" in expected
    assert "Synthetic fixture text, not a real project claim." in expected
    company_tables["companies"][0]["aliases"] = "Fixture Co"
    write_csv(folder / "companies.csv", "companies", company_tables["companies"])
    with pytest.raises(ValueError, match="CSV inputs changed"):
        load_bundle(folder, out / "summary.json")


def test_html_has_scopes_citations_collapsed_history_and_inert_text(company_tables):
    """Stored names/quotes must not execute, and all source context remains reachable."""
    company_tables["companies"][0]["canonical_name"] = '<img src=x onerror=alert(1)>'
    company_tables["evidence"][0]["quote"] = '</script><script>alert(1)</script>'
    brief = build_company_briefs(company_tables, AS_OF)[0]
    html = render_company_html(brief, selected=True)
    soup = BeautifulSoup(html, "html.parser")
    assert not soup.select("img,script")
    assert soup.h2.text == '<img src=x onerror=alert(1)>'
    assert not soup.select_one(".brief-older").has_attr("open")
    assert "An amount ceiling, not drawn cash." in soup.get_text()
    assert "city precision" in soup.get_text()
    assert "USD 100" in soup.get_text()
    assert soup.select_one(".brief-sources a")["href"] == "https://example.com/fixture-release"
    assert "Sources checked on unreported" in soup.get_text()


def test_real_registry_and_estruxture_window():
    """Guard the actual demo against missing aliases and confusing project tags with deal dates."""
    tables = load_tables(ROOT / "data")
    assert mapping_problems(tables) == []
    briefs = build_company_briefs(tables, date(2026, 11, 30))
    brief = next(b for b in briefs if b["company"]["canonical_name"] == "eStruxture")
    assert [p["project_id"] for p in brief["projects"]] == ["P001", "P021", "P034"]
    assert [d["record"]["deal_id"] for d in brief["deals"]["recent"]] == ["D007", "D006"]
    assert [d["record"]["deal_id"] for d in brief["deals"]["older"]] == ["D005", "D008"]
    assert brief["checked_on"] == ["2026-11-16"]
    q01 = next(p for p in tables["projects"] if p["project_id"] == "P005")
    assert "classification is left blank" not in q01["notes"]
    assert q01["backer_types"] == "infrastructure_fund"
