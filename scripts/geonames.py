"""Use GeoNames' Canada country dump locally when an API lookup cannot resolve."""

import csv
from io import BytesIO, TextIOWrapper
from zipfile import ZipFile, BadZipFile

from scripts.geocode import PROVINCE_NAMES, comparable_name, query_text, valid_coordinates


DUMP_URL = "https://download.geonames.org/export/dump/CA.zip"
MUNICIPAL_CODES = {"ADM2", "ADM3", "ADM4"}
POPULATED_CODES = {"PPL", "PPLC", "PPLA", "PPLA2", "PPLA3", "PPLA4"}


def read_places(body):
    """Retain named administrative areas and populated places, not buildings."""
    places = []
    with ZipFile(BytesIO(body)) as archive:
        with archive.open("CA.txt") as source:
            for row in csv.reader(TextIOWrapper(source, encoding="utf-8"), delimiter="\t"):
                if len(row) != 19 or row[8] != "CA":
                    continue
                if row[7] not in MUNICIPAL_CODES | POPULATED_CODES | {"ADM1"}:
                    continue
                places.append({"geoname_id": row[0], "name": row[1],
                               "names": [row[1], row[2]] + row[3].split(","),
                               "lat": row[4], "lon": row[5], "feature_code": row[7],
                               "admin1": row[10], "modified_date": row[18]})
    return places


def province_codes(places):
    """Read province identifiers from ADM1 records instead of assuming ISO codes."""
    codes = {}
    for place in places:
        if place["feature_code"] != "ADM1":
            continue
        for province, name in PROVINCE_NAMES.items():
            if comparable_name(name) in [comparable_name(item) for item in place["names"]]:
                codes[province] = place["admin1"]
    return codes


def choose_place(places, city, province):
    """Require a unique name and province match; never choose by population."""
    admin1 = province_codes(places).get(province)
    if admin1 is None:
        return None
    matches = []
    for place in places:
        if place["admin1"] != admin1 or not valid_coordinates(place):
            continue
        if not city:
            if place["feature_code"] == "ADM1":
                matches.append(place)
        elif place["feature_code"] != "ADM1":
            if comparable_name(city) in [comparable_name(name) for name in place["names"]]:
                matches.append(place)
    # Municipality boundaries are a better match for a reported municipality
    # than a separate populated-place point bearing the same name.
    municipal = [place for place in matches if place["feature_code"] in MUNICIPAL_CODES]
    if municipal:
        matches = municipal
    return matches[0] if len(matches) == 1 else None


def resolve_offline(projects, cache, fetcher):
    """Fetch the country dump once, then resolve all remaining queries locally."""
    metadata, body = fetcher.fetch(DUMP_URL)
    if metadata.get("error"):
        reason = f"GeoNames unavailable: {metadata['error']}"
        for entry in cache.values():
            if entry.get("status") == "unresolved":
                entry["offline_reason"] = reason
        print(reason)
        return
    try:
        places = read_places(body)
    except (BadZipFile, KeyError, UnicodeError) as error:
        print(f"GeoNames dump could not be read: {error}")
        return
    for project in projects:
        if project["province"] not in PROVINCE_NAMES or project["geo_precision"] == "site":
            continue
        city, province = project["city"], project["province"]
        query = query_text(city, province)
        previous = cache.get(query, {})
        if previous.get("status") == "resolved":
            continue
        selected = choose_place(places, city, province)
        if selected is None:
            previous["offline_reason"] = "No unique municipality/province match in GeoNames Canada."
            cache[query] = previous
            continue
        cache[query] = {"query": query, "status": "resolved", "provider": "geonames",
                        "url": DUMP_URL, "accessed_date": metadata["accessed_date"],
                        "geoname_id": selected["geoname_id"], "display_name": selected["name"],
                        "feature_code": selected["feature_code"], "admin1": selected["admin1"],
                        "modified_date": selected["modified_date"], "lat": selected["lat"],
                        "lon": selected["lon"], "geo_precision": "city" if city else "province",
                        "previous_api_result": previous}
