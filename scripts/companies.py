"""Resolve exact recorded names without fuzzy matching or ownership inference."""

from scripts.common import split_values


# These existing deal strings describe financing/property counterparties or an asset.
# Every other party must be mapped, so a new operator cannot silently disappear.
# This is a routing exception list, not a researched company classification.
NON_OPERATOR_DEAL_PARTIES = {
    "La Caisse", "CIM Group", "DataHiveOne", "CDPQ", "Fengate Asset Management",
    "Scotiabank", "National Bank", "BMO Bank of Montreal", "Deutsche Bank",
    "Infrastructure at Goldman Sachs Alternatives", "Desjardins Group",
    "Export Development Canada", "Allied Properties REIT", "Greenview Industrial Gateway",
}


def company_index(companies):
    """Map literal aliases to stable IDs; validation rejects ambiguous aliases."""
    index = {}
    for company in companies:
        for alias in split_values(company["aliases"]):
            index[alias] = company["company_id"]
    return index


def deal_parties(deal):
    """Read both party columns with the same semicolon convention as projects."""
    return split_values(deal["acquirer_investor"]) + split_values(deal["target_counterparty"])


def mapping_problems(tables):
    """Return routing errors without treating aliases as new research claims."""
    problems = []
    recorded = set()
    for project in tables["projects"]:
        recorded.update(split_values(project["developer_operator"]))
    for deal in tables["deals"]:
        recorded.update(deal_parties(deal))
    seen = set()
    for number, company in enumerate(tables["companies"], start=2):
        aliases = split_values(company["aliases"])
        if not company["canonical_name"] or company["canonical_name"] not in aliases:
            problems.append(("companies", number, "canonical_name", "must be a non-empty recorded alias"))
        for alias in aliases:
            if alias not in recorded:
                problems.append(("companies", number, "aliases", f"not an exact recorded operator or party: {alias!r}"))
            if alias in seen:
                problems.append(("companies", number, "aliases", f"ambiguous or repeated alias: {alias!r}"))
            seen.add(alias)
    index = company_index(tables["companies"])
    for table, fields in (("projects", ["developer_operator"]),
                         ("deals", ["acquirer_investor", "target_counterparty"])):
        for number, row in enumerate(tables[table], start=2):
            for field in fields:
                for name in split_values(row[field]):
                    exempt = table == "deals" and name in NON_OPERATOR_DEAL_PARTIES
                    if name not in index and not exempt:
                        problems.append((table, number, field, f"unmapped company: {name!r}"))
    return problems
