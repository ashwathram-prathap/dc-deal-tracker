"""Exercise clean data and each validator failure without network access."""

import pytest

from scripts.schema import COLUMNS
from scripts.tag import generate_tags
from scripts.validate import check_canonical_names, validate_data
from tests.conftest import AS_OF, add_fixture_evidence


def test_clean_data(clean_tables, save_tables):
    """A completely covered fixture must pass."""
    assert validate_data(save_tables(clean_tables), AS_OF) == []


def test_empty_data(save_tables):
    """Header-only files are a valid foundation, not evidence of coverage."""
    assert validate_data(save_tables({table: [] for table in COLUMNS}), AS_OF) == []


@pytest.mark.parametrize("table,field,value,problem", [
    ("projects", "province", "ZZ", "contains an invalid enum value"),
    ("projects", "developer_type", "bank", "contains an invalid enum value"),
    ("projects", "developer_type", "telco;hyperscaler", "contains an invalid enum value"),
    ("projects", "use_case", "ai_compute;guess", "contains an invalid enum value"),
    ("projects", "backer_types", "telco;telco", "contains a repeated value"),
    ("projects", "announced_date", "2025-02-29", "invalid date or precision"),
    ("projects", "last_verified", "2026", "invalid date or precision"),
    ("projects", "capacity_mw", "-1", "must be a finite positive number"),
    ("projects", "capacity_mw", "0", "must be a finite positive number"),
    ("projects", "capacity_mw", "NaN", "must be a finite positive number"),
    ("projects", "capacity_mw", "Infinity", "must be a finite positive number"),
    ("projects", "capacity_mw", "ten", "must be a finite positive number"),
    ("projects", "capacity_mw_type", "", "required with capacity_mw"),
    ("projects", "investment_currency", "", "required when investment_amount is present"),
    ("projects", "investment_currency", "dollars", "must be a three-letter currency code"),
    ("projects", "analyst_note", "Looks promising", "must start with DRAFT:"),
    ("projects", "auto_tags", "early_stage", "stale tags; expected ''"),
    ("projects", "lat", "100", "invalid coordinate"),
    ("projects", "geo_precision", "", "required with coordinates"),
    ("deals", "date", "2024-13", "invalid date or precision"),
    ("deals", "status", "complete", "contains an invalid enum value"),
    ("deals", "value_amount", "-1", "must be a finite positive number"),
    ("deals", "value_currency", "", "required when value_amount is present"),
    ("deals", "project_ids", "P999", "unknown project 'P999'"),
])
def test_single_field_errors(clean_tables, save_tables, table, field, value, problem):
    """Changing one property gives exactly its intended diagnostic."""
    clean_tables[table][0][field] = value
    if field != "auto_tags":
        clean_tables["projects"][0]["auto_tags"] = generate_tags(
            clean_tables["projects"][0], clean_tables["deals"], AS_OF
        )
    add_fixture_evidence(clean_tables)
    errors = validate_data(save_tables(clean_tables), AS_OF)
    assert errors == [f"{table}.csv: row 2, column {field}: {problem}"]


@pytest.mark.parametrize("table,field,value,problem", [
    ("evidence", "evidence_id", "E1", "invalid identifier"),
    ("projects", "project_id", "bad", "invalid identifier"),
    ("deals", "deal_id", "bad", "invalid identifier"),
])
def test_bad_ids(clean_tables, save_tables, table, field, value, problem):
    """Check identifier format without generating unrelated broken links."""
    if table == "projects":
        clean_tables["deals"][0]["project_ids"] = value
    clean_tables[table][0][field] = value
    if table != "evidence":
        add_fixture_evidence(clean_tables)
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        f"{table}.csv: row 2, column {field}: {problem}"
    ]


@pytest.mark.parametrize("table,field", [
    ("projects", "project_id"), ("deals", "deal_id"), ("evidence", "evidence_id"),
])
def test_duplicate_ids(clean_tables, save_tables, table, field):
    """Each table owns a unique stable identifier space."""
    clean_tables[table].append(clean_tables[table][0].copy())
    row_number = len(clean_tables[table]) + 1
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        f"{table}.csv: row {row_number}, column {field}: duplicate identifier"
    ]


@pytest.mark.parametrize("field,value,problem", [
    ("quote", "word " * 41, "exceeds 40 words"),
    ("quote", "", "must not be blank"),
    ("quote", "   ", "must not be blank"),
    ("source_url", "", "must not be blank"),
    ("source_url", "ftp://example.com/page", "must be an exact HTTP(S) page URL"),
    ("source_url", "https://example.com/", "must be an exact HTTP(S) page URL"),
    ("accessed_date", "2026-11", "invalid date or precision"),
    ("source_type", "blog", "contains an invalid enum value"),
    ("check_status", "", "must not be blank"),
])
def test_evidence_metadata(clean_tables, save_tables, field, value, problem):
    """Metadata and quote length are enforceable even before page checks."""
    clean_tables["evidence"][0][field] = value
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        f"evidence.csv: row 2, column {field}: {problem}"
    ]


def test_missing_evidence(clean_tables, save_tables):
    """A factual cell without a ledger row must fail."""
    clean_tables["evidence"].pop(0)
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        "projects.csv: row 2, column name: missing evidence for this exact value"
    ]


def test_wrong_evidence_value(clean_tables, save_tables):
    """A matching record and field alone cannot cover the wrong value."""
    clean_tables["evidence"][0]["value"] = "Other centre"
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        "evidence.csv: row 2, column value: differs from recorded value; conflicts require notes",
        "projects.csv: row 2, column name: missing evidence for this exact value",
    ]


def test_conflict_with_notes(clean_tables, save_tables):
    """Preserve a conflicting quote alongside coverage of the chosen value."""
    conflict = clean_tables["evidence"][0].copy()
    conflict.update({"evidence_id": "E9999", "value": "Former fixture name"})
    clean_tables["evidence"].append(conflict)
    clean_tables["projects"][0]["notes"] = "Fixture conflict: current primary name used."
    assert validate_data(save_tables(clean_tables), AS_OF) == []


@pytest.mark.parametrize("field,value,problem", [
    ("record_id", "P999", "unknown record"),
    ("field", "invented_column", "not an evidence-required field for this record"),
    ("field", "owners_backers", "supported cell is blank"),
])
def test_dangling_evidence(clean_tables, save_tables, field, value, problem):
    """An extra bad row does not remove the original field's coverage."""
    bad = clean_tables["evidence"][0].copy()
    bad["evidence_id"] = "E9999"
    bad[field] = value
    clean_tables["evidence"].append(bad)
    number = len(clean_tables["evidence"]) + 1
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        f"evidence.csv: row {number}, column {field}: {problem}"
    ]


def test_headers(clean_tables, save_tables):
    """Wrong column order is an explicit file error."""
    folder = save_tables(clean_tables)
    path = folder / "projects.csv"
    path.write_text("wrong,header\n", encoding="utf-8")
    errors = validate_data(folder, AS_OF)
    assert len(errors) == 1
    assert errors[0].startswith("projects.csv: row 1, column header/file: headers must be exactly")


def test_missing_cell(clean_tables, save_tables):
    """A short CSV row is rejected rather than silently treated as blanks."""
    folder = save_tables(clean_tables)
    path = folder / "projects.csv"
    path.write_text(",".join(COLUMNS["projects"]) + "\nP001\n", encoding="utf-8")
    assert validate_data(folder, AS_OF) == [
        "projects.csv: row 1, column header/file: row 2 has the wrong number of cells"
    ]


def test_developer_type_requires_evidence(clean_tables, save_tables):
    """A developer category is a sourced fact, not an automatic inference."""
    project = clean_tables["projects"][0]
    project["developer_type"] = "hyperscaler"
    project["auto_tags"] = generate_tags(project, clean_tables["deals"], AS_OF)
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        "projects.csv: row 2, column developer_type: missing evidence for this exact value"
    ]


def test_missing_marker(clean_tables, save_tables):
    """The M2 map coverage requirement must fail when a project is unmapped."""
    project = clean_tables["projects"][0]
    project.update(lat="", lon="", geo_precision="")
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        "projects.csv: row 2, column lat/lon: coordinates required for a map marker"
    ]


def test_province_marker(clean_tables, save_tables):
    """A province-only row can pass with an explicitly coarse point."""
    project = clean_tables["projects"][0]
    project.update(city="", geo_precision="province")
    add_fixture_evidence(clean_tables)
    assert validate_data(save_tables(clean_tables), AS_OF) == []
    project["province"] = ""
    add_fixture_evidence(clean_tables)
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        "projects.csv: row 2, column province: required for province precision"
    ]


def test_recapitalization_needs_evidence(clean_tables, save_tables):
    """The new type is valid only when its own exact value is covered."""
    clean_tables["deals"][0]["deal_type"] = "recapitalization"
    add_fixture_evidence(clean_tables)
    assert validate_data(save_tables(clean_tables), AS_OF) == []
    clean_tables["evidence"] = [row for row in clean_tables["evidence"]
                                if not (row["record_id"] == "D001" and row["field"] == "deal_type")]
    assert validate_data(save_tables(clean_tables), AS_OF) == [
        "deals.csv: row 2, column deal_type: missing evidence for this exact value"
    ]


@pytest.mark.parametrize("table,field", [
    ("projects", "developer_operator"), ("deals", "target_counterparty"),
    ("evidence", "value"),
])
def test_known_name_alias_is_rejected(table, field):
    """Approved aliases cannot silently split entity filters and evidence values."""
    row = dict.fromkeys(COLUMNS[table], "")
    row[field] = "eStruxture Data Centers"
    if table == "evidence":
        row["field"] = "developer_operator"
    errors = []
    check_canonical_names(row, table, 2, errors)
    assert errors == [f"{table}.csv: row 2, column {field}: use canonical name 'eStruxture'"]


def test_canonical_value_preserves_verbatim_source_name(clean_tables, save_tables):
    """Normalization must never rewrite a quotation containing the original name."""
    clean_tables["projects"][0]["developer_operator"] = "eStruxture"
    clean_tables["companies"] = [{"company_id": "C001", "canonical_name": "eStruxture", "aliases": "eStruxture"}]
    add_fixture_evidence(clean_tables)
    item = next(row for row in clean_tables["evidence"] if row["field"] == "developer_operator")
    item["quote"] = "eStruxture Data Centers (eStruxture)"
    assert validate_data(save_tables(clean_tables), AS_OF) == []
