"""Define the CSV contract once so readers, writers, and checks agree."""

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

PROJECT_COLUMNS = [
    "project_id", "name", "developer_operator", "developer_type", "owners_backers",
    "backer_types", "province", "city", "lat", "lon", "geo_precision",
    "capacity_mw", "capacity_mw_type", "capacity_phase_note", "power_source",
    "status", "announced_date", "expected_online", "investment_amount",
    "investment_currency", "investment_scope", "use_case", "auto_tags",
    "analyst_note", "last_verified", "notes",
]

DEAL_COLUMNS = [
    "deal_id", "date", "deal_type", "acquirer_investor", "target_counterparty",
    "project_ids", "value_amount", "value_currency", "status", "summary", "notes",
]

EVIDENCE_COLUMNS = [
    "evidence_id", "record_id", "field", "value", "source_url", "source_name",
    "source_type", "published_date", "quote", "accessed_date", "check_status",
]

COMPANY_COLUMNS = ["company_id", "canonical_name", "aliases"]

COLUMNS = {
    "projects": PROJECT_COLUMNS,
    "deals": DEAL_COLUMNS,
    "evidence": EVIDENCE_COLUMNS,
    "companies": COMPANY_COLUMNS,
}
ID_FIELDS = {
    "projects": "project_id", "deals": "deal_id", "evidence": "evidence_id",
    "companies": "company_id",
}
ID_PATTERNS = {
    "projects": r"P[0-9]{3,}",
    "deals": r"D[0-9]{3,}",
    "evidence": r"E[0-9]{4,}",
    "companies": r"C[0-9]{3,}",
}

# Fengate's release explicitly equates these names; this is not fuzzy matching.
NAME_ALIASES = {"eStruxture Data Centers": "eStruxture"}
CANONICAL_NAME_FIELDS = {
    "projects": {"developer_operator", "owners_backers"},
    "deals": {"acquirer_investor", "target_counterparty", "summary"},
}

EVIDENCE_EXEMPT = {
    "project_id", "deal_id", "lat", "lon", "geo_precision", "auto_tags",
    "analyst_note", "last_verified", "notes",
}
EVIDENCE_REQUIRED = {}
for table in ("projects", "deals"):
    EVIDENCE_REQUIRED[table] = set(COLUMNS[table]) - EVIDENCE_EXEMPT

PROVINCES = {"AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT"}
BACKER_TYPES = {
    "hyperscaler", "telco", "colocation", "private_equity",
    "infrastructure_fund", "pension", "utility", "government",
    "energy_company", "crypto_miner", "other",
}
USE_CASES = {
    "colocation", "hyperscale_cloud", "ai_compute", "sovereign_ai",
    "enterprise", "crypto_to_ai", "other",
}
AUTO_TAGS = {
    "pe_infra_pension_backed", "recent_transaction", "large_scale",
    "early_stage", "ai_focused", "hyperscaler_linked",
}
ENUMS = {
    "companies": {},
    "projects": {
        "province": PROVINCES,
        "backer_types": BACKER_TYPES,
        "developer_type": BACKER_TYPES,
        "geo_precision": {"city", "site", "province"},
        "capacity_mw_type": {"it_load", "grid_power", "unspecified"},
        "status": {"announced", "permitting", "under_construction", "operational", "paused", "cancelled"},
        "use_case": USE_CASES,
        "auto_tags": AUTO_TAGS,
    },
    "deals": {
        "deal_type": {"acquisition", "merger", "joint_venture", "equity_raise", "debt_financing", "project_financing", "recapitalization", "partnership", "divestiture", "other"},
        "status": {"announced", "closed", "terminated"},
    },
    "evidence": {
        "source_type": {"press_release", "company_page", "government", "regulator_utility", "filing", "news"},
        "check_status": {"verified", "fuzzy", "not_found", "unreachable", "unchecked"},
    },
}
MULTI_VALUE_FIELDS = {"backer_types", "use_case", "auto_tags"}
DATE_FIELDS = {
    "companies": set(),
    "projects": {"announced_date", "last_verified"},
    "deals": {"date"},
    "evidence": {"published_date", "accessed_date"},
}
FULL_DATE_FIELDS = {"last_verified", "accessed_date"}
POSITIVE_NUMBER_FIELDS = {
    "companies": set(),
    "projects": {"capacity_mw", "investment_amount"},
    "deals": {"value_amount"},
    "evidence": set(),
}
AMOUNT_CURRENCIES = {
    "companies": {},
    "projects": {"investment_amount": "investment_currency"},
    "deals": {"value_amount": "value_currency"},
    "evidence": {},
}
REQUIRED_EVIDENCE_METADATA = {
    "record_id", "field", "value", "source_url", "source_name", "source_type",
    "quote", "accessed_date", "check_status",
}
