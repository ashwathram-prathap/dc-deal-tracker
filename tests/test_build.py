"""Check output semantics, source fidelity and clean builds without network access."""

import json
import subprocess
import sys
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from openpyxl import load_workbook

from scripts.audit import render_audit
from scripts.brief import render_brief
from scripts.build_site import render_site
from scripts.demo import render_demo
from scripts.map_assets import MAP_ASSETS
from scripts.common import write_csv
from scripts.export_xlsx import write_workbook
from scripts.method import METHOD
from scripts.output_common import load_bundle
from scripts.schema import COLUMNS, ROOT
from scripts.summary import build_summary, write_summary
from scripts.tag import generate_tags
from tests.conftest import AS_OF, add_fixture_evidence, blank_row


BOUNDARIES = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {"province": "QC", "name": "Synthetic province"},
        "geometry": {"type": "Polygon", "coordinates": [[[-70, 45], [-60, 45], [-65, 50], [-70, 45]]]},
    }],
    "source_url": "https://example.com/synthetic-boundaries",
}


def varied_tables(clean_tables):
    """Use mixed units, shared deal links and an unknown capacity to catch false totals."""
    tables = deepcopy(clean_tables)
    first = tables["projects"][0]
    first["owners_backers"] = "Fixture Pension;Fixture Fund"
    first["backer_types"] = "pension;infrastructure_fund"
    second = deepcopy(first)
    second.update({"project_id": "P002", "name": "Second fixture", "capacity_mw": "100.1",
                   "capacity_mw_type": "grid_power", "province": "QC", "owners_backers": "",
                   "backer_types": "", "developer_type": "hyperscaler"})
    third = deepcopy(second)
    third.update({"project_id": "P003", "name": "Unknown power", "capacity_mw": "",
                  "capacity_mw_type": "", "developer_type": "", "city": "", "geo_precision": "province"})
    tables["projects"].extend([second, third])
    tables["deals"][0].update({"date": "2026-01-01", "deal_type": "acquisition",
                              "project_ids": "P001;P002", "status": "closed"})
    other = deepcopy(tables["deals"][0])
    other.update({"deal_id": "D002", "date": "2025-01", "deal_type": "debt_financing",
                  "project_ids": "P001", "status": "announced", "value_amount": "", "value_currency": ""})
    tables["deals"].append(other)
    for project in tables["projects"]:
        project["auto_tags"] = generate_tags(project, tables["deals"], AS_OF)
    add_fixture_evidence(tables)
    return tables


def test_summary_separates_units_and_deduplicates_links(clean_tables):
    """Two transactions touching one project must not double-count that project."""
    tables = varied_tables(clean_tables)
    tables["evidence"][0]["check_status"] = "verified"
    tables["evidence"][1]["check_status"] = "fuzzy"
    summary = build_summary(tables, AS_OF)
    assert summary["capacity_mw"] == {
        "it_load": {"total": "10.25", "projects": 1},
        "grid_power": {"total": "100.1", "projects": 1},
        "unspecified": {"total": "0", "projects": 0},
    }
    assert summary["counts"]["projects_with_reported_mw"] == 2
    assert summary["deal_activity"]["recent_deals"] == 2
    assert summary["deal_activity"]["recent_projects"] == 2
    assert summary["deal_activity"]["recent_project_ids"] == ["P001", "P002"]
    assert summary["deal_activity"]["financing_values_disclosed"] == 0
    assert summary["projects"]["by_backer_type"]["unreported"] == 2
    assert summary["tags"]["pe_infra_pension_backed"] == 1
    assert summary["evidence"]["verified_percent"] == 100 / len(tables["evidence"])
    assert summary["counts"]["manual_check_rows"] == len(tables["evidence"]) - 1


def test_decimal_totals_do_not_drift(clean_tables):
    """Reported tenths should not acquire floating-point rounding artifacts."""
    tables = deepcopy(clean_tables)
    tables["projects"][0]["capacity_mw"] = "0.1"
    second = deepcopy(tables["projects"][0])
    second.update({"project_id": "P002", "capacity_mw": "0.2"})
    tables["projects"].append(second)
    summary = build_summary(tables, AS_OF)
    assert Decimal(summary["capacity_mw"]["it_load"]["total"]) == Decimal("0.3")
    assert summary["capacity_mw"]["it_load"]["total"] == "0.3"


def test_empty_dataset_has_no_fake_percentage():
    """A zero denominator is unknown, not a claim of complete verification."""
    summary = build_summary({key: [] for key in COLUMNS}, AS_OF)
    assert summary["counts"]["projects"] == 0
    assert summary["evidence"]["verified_percent"] is None
    assert len(summary["observations"]) == 5
    assert "N/A" in render_brief(summary)


def test_stale_summary_is_rejected(clean_tables, save_tables, tmp_path):
    """An edit after aggregation cannot silently leak into only some outputs."""
    folder = save_tables(clean_tables)
    path = tmp_path / "summary.json"
    write_summary(folder, path, AS_OF)
    load_bundle(folder, path)
    clean_tables["projects"][0]["notes"] = "A new scope caveat."
    write_csv(folder / "projects.csv", "projects", clean_tables["projects"])
    with pytest.raises(ValueError, match="CSV inputs changed"):
        load_bundle(folder, path)


def test_summary_refuses_invalid_input(clean_tables, save_tables, tmp_path):
    """No summary should be published after evidence coverage breaks."""
    clean_tables["evidence"].pop()
    with pytest.raises(ValueError, match="Cannot build from invalid data"):
        write_summary(save_tables(clean_tables), tmp_path / "summary.json", AS_OF)


def test_site_embeds_exact_records_without_script_injection(clean_tables):
    """A quote containing a closing-script string must remain inert data."""
    tables = varied_tables(clean_tables)
    tables["evidence"][0]["quote"] = '</script><script>window.injected=true</script> Montréal'
    summary = build_summary(tables, AS_OF)
    html = render_site(tables, summary, BOUNDARIES)
    soup = BeautifulSoup(html, "html.parser")
    embedded = json.loads(soup.find("script", id="tracker-data").string)
    assert embedded["evidence"] == tables["evidence"]
    assert embedded["projects"] == tables["projects"]
    assert embedded["deals"] == tables["deals"]
    assert embedded["summary"] == summary
    assert embedded["boundaries"] == BOUNDARIES
    assert embedded["map_assets"] == MAP_ASSETS
    assert "leaflet.markercluster@1.5.3" in MAP_ASSETS["cluster_js"]["url"]
    assert all(asset["integrity"].startswith("sha384-") for asset in MAP_ASSETS.values())
    assert len(soup.find_all("script")) == 2
    assert not soup.select("script[src], link[href]")
    assert not soup.select("iframe")
    assert soup.find(id="tab-company")["aria-selected"] == "true"
    assert soup.select("[role=tab]")[0]["id"] == "tab-company"
    assert soup.find(id="tab-deals")["aria-selected"] == "false"
    assert soup.find(id="filter-backed")["type"] == "checkbox"
    assert soup.find(id="filter-recent")["type"] == "checkbox"
    assert soup.find(id="canada-map").name == "div"
    assert "internet access" in soup.find(id="map-status").text
    assert "__DATA__" not in html and "__STYLE__" not in html and "__SCRIPT__" not in html


def test_real_boundaries_are_embedded_and_credited(clean_tables):
    """The local file must carry every division without fetching geometry or tiles."""
    boundaries = json.loads((ROOT / "data" / "canada_provinces.geojson").read_text())
    html = render_site(clean_tables, build_summary(clean_tables, AS_OF), boundaries)
    soup = BeautifulSoup(html, "html.parser")
    embedded = json.loads(soup.find("script", id="tracker-data").string)
    assert embedded["boundaries"] == boundaries
    assert len(embedded["boundaries"]["features"]) == 13
    method = dict(embedded["method"])
    assert boundaries["source_url"] in method["Map boundaries"]
    assert boundaries["license_url"] in method["Map boundaries"]
    assert "public domain" in method["Map boundaries"]
    script = soup.find_all("script")[-1].string
    assert "fetch(" not in script and "XMLHttpRequest" not in script
    assert "tileLayer(" not in script
    credit = soup.select_one(".map-credit")
    assert "Natural Earth admin-1" in credit.text
    assert credit.find("a", href=boundaries["license_url"])
    assert "MarkerCluster.Default.css" not in html


def test_workbook_preserves_numbers_blanks_quotes_and_methods(clean_tables, tmp_path):
    """Excel must retain numeric cells, source URLs and literal untrusted strings."""
    tables = varied_tables(clean_tables)
    tables["projects"][0]["notes"] = "=HYPERLINK(\"https://example.com/\", \"not a formula\")"
    tables["evidence"][0]["quote"] = "=1+1"
    summary = build_summary(tables, AS_OF)
    path = tmp_path / "tracker.xlsx"
    write_workbook(tables, summary, path)
    workbook = load_workbook(path, data_only=False)
    assert workbook.sheetnames == ["Summary", "Projects", "Deals", "Evidence", "Method"]
    for sheet in workbook:
        assert sheet.freeze_panes == "A2"
        assert sheet.auto_filter.ref == sheet.dimensions
        assert sheet.cell(1, 1).font.bold
    projects = workbook["Projects"]
    columns = {cell.value: cell.column for cell in projects[1]}
    capacity = projects.cell(2, columns["capacity_mw"])
    assert capacity.value == 10.25 and capacity.data_type == "n"
    assert "MW · it_load" in capacity.number_format
    assert projects.cell(4, columns["capacity_mw"]).value is None
    assert "province precision" in projects.cell(4, columns["lat"]).number_format
    assert projects.cell(2, columns["notes"]).data_type == "s"
    evidence = workbook["Evidence"]
    cols = {cell.value: cell.column for cell in evidence[1]}
    assert evidence.cell(2, cols["quote"]).value == "=1+1"
    assert evidence.cell(2, cols["quote"]).data_type == "s"
    assert evidence.cell(2, cols["source_url"]).hyperlink.target == tables["evidence"][0]["source_url"]
    assert list(workbook["Method"].values)[1:] == METHOD
    assert list(evidence.values)[0] == tuple(COLUMNS["evidence"])


def test_brief_has_five_derived_observations_and_empty_opinions(clean_tables):
    """The brief must never fill the owner's interpretation or sum financing values."""
    summary = build_summary(varied_tables(clean_tables), AS_OF)
    brief = render_brief(summary)
    for item in summary["observations"]:
        assert item["text"] in brief
    assert len([line for line in brief.splitlines() if line[:1].isdigit()]) == 5
    opinions = brief.split("## My read (Ashwathram to write)")[1].split("Method:")[0]
    assert [line for line in opinions.splitlines() if line.startswith("-")] == ["- ", "- ", "- "]
    assert len(brief.split()) < 450


def test_audit_includes_all_sample_evidence_and_linked_deals(clean_tables):
    """Small datasets sample safely; a saved seed makes the review repeatable."""
    tables = varied_tables(clean_tables)
    text = render_audit(tables, count=10, seed=7)
    assert text == render_audit(tables, count=10, seed=7)
    assert text.count("=== P") == 3
    for item in tables["evidence"]:
        assert item["evidence_id"] in text
        assert item["quote"] in text
    assert "Linked transaction: D001" in text
    assert "capacity_mw: [blank]" in text
    assert "Project audit: 0 of 0" in render_audit({table: [] for table in COLUMNS})
    with pytest.raises(ValueError, match="positive"):
        render_audit(tables, count=0)


def test_recapitalizations_are_counted_once(clean_tables):
    """A stake increase labelled recapitalization must not inflate other deal counts."""
    tables = varied_tables(clean_tables)
    recap = deepcopy(tables["deals"][0])
    recap.update(deal_id="D003", deal_type="recapitalization")
    tables["deals"].append(recap)
    summary = build_summary(tables, AS_OF)
    activity = summary["deal_activity"]
    assert summary["counts"]["deals"] == 3
    assert activity["acquisition_ids"] == ["D001"]
    assert activity["financing_ids"] == ["D002"]
    assert activity["recapitalization_ids"] == ["D003"]
    assert activity["recapitalizations"] == 1


def test_demo_numbers_follow_summary(clean_tables):
    """The guide must follow changed data rather than retain hard-coded demo counts."""
    summary = build_summary(varied_tables(clean_tables), AS_OF)
    demo = render_demo(summary)
    assert "| Projects | **3** | `counts.projects` |" in demo
    assert "| Transactions | **2** | `counts.deals` |" in demo
    assert "| Acquisitions | **1** | `deal_activity.acquisitions` |" in demo
    assert "| Debt/project financings and equity raises | **1** |" in demo
    assert "| Evidence quotations verified | **0.00%** |" in demo
    assert demo.count(" | `") == 5
    assert "**N/A**" in render_demo(build_summary({key: [] for key in COLUMNS}, AS_OF))


def test_all_output_commands_in_a_clean_directory(clean_tables, save_tables, tmp_path):
    """Build every artifact with no prior output or network/cache dependency."""
    folder = save_tables(clean_tables)
    (folder / "canada_provinces.geojson").write_text(json.dumps(BOUNDARIES))
    out_dir = tmp_path / "fresh-output"
    site_dir = tmp_path / "fresh-site"
    modules = ["summary", "build_site", "export_xlsx", "brief", "company_briefs", "demo"]
    for module in modules:
        command = [sys.executable, "-m", "scripts." + module, "--data-dir", str(folder), "--out-dir", str(out_dir)]
        if module == "summary":
            command.extend(["--as-of", AS_OF.isoformat()])
        if module == "build_site":
            command.extend(["--site-dir", str(site_dir)])
        if module == "demo":
            command.extend(["--demo-path", str(tmp_path / "DEMO.md")])
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
    assert (out_dir / "summary.json").exists()
    assert (out_dir / "brief.md").exists()
    assert (out_dir / "Canada_Data_Centre_Tracker.xlsx").exists()
    assert (site_dir / "index.html").exists()
    assert (tmp_path / "DEMO.md").exists()
