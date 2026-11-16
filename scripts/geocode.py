"""Resolve project locations once, using Nominatim and an offline fallback."""

import argparse
import json
import math
import unicodedata
from pathlib import Path
from urllib.parse import urlencode

from scripts.common import read_csv, write_csv
from scripts.fetch import Fetcher, write_json
from scripts.schema import DATA_DIR, ROOT


POLICY_URL = "https://operations.osmfoundation.org/policies/nominatim/"
POLICY_VERSION = 2
MAX_NEW_LOOKUPS = 40
PROVINCE_NAMES = {
    "AB": "Alberta", "BC": "British Columbia", "MB": "Manitoba",
    "NB": "New Brunswick", "NL": "Newfoundland and Labrador",
    "NS": "Nova Scotia", "NT": "Northwest Territories", "NU": "Nunavut",
    "ON": "Ontario", "PE": "Prince Edward Island", "QC": "Quebec",
    "SK": "Saskatchewan", "YT": "Yukon",
}


def comparable_name(value):
    """Compare accents and case without substituting a nearby municipality."""
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    return "".join(character for character in decomposed if not unicodedata.combining(character))


def valid_coordinates(result):
    """Reject incomplete, nonfinite, or out-of-range provider coordinates."""
    try:
        lat, lon = float(result["lat"]), float(result["lon"])
    except (KeyError, ValueError, TypeError):
        return False
    return math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180


def choose_city(results, city, province):
    """Accept one matching municipality in the reported Canadian province."""
    matches = {}
    # This is an English/French name equivalence, not a fuzzy place-name match.
    requested = comparable_name(city)
    if requested == "quebec city":
        requested = "quebec"
    for result in results:
        address = result.get("address", {})
        if address.get("country_code") != "ca" or f"CA-{province}" not in address.values():
            continue
        if result.get("type") not in {"administrative", "city", "town", "village", "municipality"}:
            continue
        if result.get("addresstype") not in {None, "city", "town", "village", "municipality", "county"}:
            continue
        names = [result.get("name", "")]
        for field in ("city", "town", "village", "municipality", "county"):
            names.append(address.get(field, ""))
        if requested not in [comparable_name(name) for name in names]:
            continue
        if valid_coordinates(result):
            matches[(result.get("osm_type"), result.get("osm_id"))] = result
    # A municipality can appear as both its boundary and a separate place point.
    boundaries = {key: value for key, value in matches.items()
                  if value.get("osm_type") == "relation" and value.get("type") == "administrative"}
    if boundaries:
        matches = boundaries
    if len(matches) != 1:
        return None
    return next(iter(matches.values()))


def choose_province(results, province):
    """Require a Canadian state-level result, not its capital or a street."""
    matches = {}
    for result in results:
        address = result.get("address", {})
        if address.get("country_code") != "ca" or f"CA-{province}" not in address.values():
            continue
        if result.get("addresstype") != "state" and result.get("type") != "state":
            continue
        if comparable_name(result.get("name", "")) != comparable_name(PROVINCE_NAMES[province]):
            continue
        if valid_coordinates(result):
            matches[(result.get("osm_type"), result.get("osm_id"))] = result
    return next(iter(matches.values())) if len(matches) == 1 else None


def query_text(city, province):
    """A missing city uses a province reference point, never its capital."""
    if city:
        return f"{city}, {province}, Canada"
    return f"{PROVINCE_NAMES[province]}, Canada"


def lookup_city(city, province, fetcher):
    """Call only the authorized API endpoint; shared spacing is two seconds."""
    query = query_text(city, province)
    params = {"q": query, "format": "jsonv2", "addressdetails": 1,
              "countrycodes": "ca", "limit": 5}
    url = "https://nominatim.openstreetmap.org/search?" + urlencode(params)
    # The user explicitly authorized this API under its published usage policy.
    # General source-page fetching still checks robots.txt, including redirects.
    metadata, body = fetcher.request_once(url)
    entry = {"query": query, "url": url, "provider": "nominatim",
             "policy_url": POLICY_URL, "policy_version": POLICY_VERSION,
             "accessed_date": metadata.get("accessed_date", ""),
             "status": "unresolved", "api_requested": True}
    if metadata.get("error") or metadata.get("status_code") != 200:
        entry["reason"] = metadata.get("error") or f"HTTP {metadata.get('status_code')}"
        entry["stop_api"] = metadata.get("status_code") in {403, 429}
        return entry
    try:
        results = json.loads(body)
        selected = choose_city(results, city, province) if city else choose_province(results, province)
    except (ValueError, TypeError, AttributeError):
        entry["reason"] = "Nominatim returned an invalid result."
        return entry
    if selected is None:
        entry["reason"] = "No unique matching municipality/province in Canada."
    else:
        entry.update({"status": "resolved", "lat": selected["lat"], "lon": selected["lon"],
                      "display_name": selected["display_name"], "osm_type": selected["osm_type"],
                      "osm_id": selected["osm_id"], "geo_precision": "city" if city else "province"})
    return entry


def geocode_projects(projects, cache, fetcher, use_api=True):
    """Reuse queries, preserve sourced site points, and list every unresolved row."""
    unresolved = []
    new_lookups = 0
    stop_api = False
    for project in projects:
        source_point = cache.get("project:" + project["project_id"], {})
        if source_point.get("status") == "resolved" and valid_coordinates(source_point):
            for field in ("lat", "lon", "geo_precision"):
                project[field] = str(source_point[field])
            continue
        if project["geo_precision"] == "site" and valid_coordinates(project):
            continue
        city, province = project["city"], project["province"]
        if province not in PROVINCE_NAMES:
            entry = {"status": "unresolved", "reason": "Missing reported province."}
        else:
            query = query_text(city, province)
            previous = cache.get(query, {})
            old_policy = (previous.get("policy_version") != POLICY_VERSION
                          and "robots.txt" in previous.get("reason", ""))
            if not previous or old_policy:
                if use_api and not stop_api and new_lookups < MAX_NEW_LOOKUPS:
                    entry = lookup_city(city, province, fetcher)
                    new_lookups += 1
                    stop_api = entry.get("stop_api", False)
                else:
                    entry = {"query": query, "status": "unresolved", "api_requested": False,
                             "reason": "API disabled, service refused access, or lookup budget reached."}
                if old_policy:
                    entry["previous_policy_result"] = previous
                cache[query] = entry
            entry = cache[query]
            if entry.get("stop_api"):
                stop_api = True
        if entry["status"] == "resolved" and valid_coordinates(entry):
            for field in ("lat", "lon"):
                project[field] = str(entry[field])
            project["geo_precision"] = entry.get("geo_precision", "city")
        else:
            for field in ("lat", "lon", "geo_precision"):
                project[field] = ""
            reason = entry.get("reason", "Unresolved.")
            if entry.get("offline_reason"):
                reason += " " + entry["offline_reason"]
            unresolved.append((project["project_id"], reason))
    return unresolved


def main():
    """Cache provenance and write coordinates and the geocoding review report."""
    from scripts.geonames import resolve_offline

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "out")
    parser.add_argument("--provider", choices=["nominatim", "geonames"], default="nominatim",
                        help="Switch to the offline dump without changing code.")
    args = parser.parse_args()
    cache_path = args.data_dir / "geocode_cache.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    projects = read_csv(args.data_dir / "projects.csv", "projects")
    fetcher = Fetcher()
    unresolved = geocode_projects(projects, cache, fetcher, args.provider == "nominatim")
    # Save API results before downloading a fallback, so an interruption loses no queries.
    write_json(cache_path, cache)
    if unresolved:
        resolve_offline(projects, cache, fetcher)
        unresolved = geocode_projects(projects, cache, fetcher, use_api=False)
    write_json(cache_path, cache)
    write_csv(args.data_dir / "projects.csv", "projects", projects)
    lines = ["# Geocoding review", "", f"Unresolved projects: {len(unresolved)}", "",
             "City/province coordinates are reference points, not precise facility addresses.",
             "City precision also covers approximate points copied from project-source maps.",
             "Data © OpenStreetMap contributors (ODbL): https://www.openstreetmap.org/copyright",
             "GeoNames fallback (CC BY 4.0): https://www.geonames.org/", "",
             f"API policy: {POLICY_URL}", ""]
    for project_id, reason in unresolved:
        lines.append(f"- {project_id}: {reason}")
    source_points = [(key, entry) for key, entry in cache.items() if key.startswith("project:")]
    if source_points:
        lines.extend(["", "## Project-source map fallbacks", ""])
        for key, entry in source_points:
            lines.append(f"- {key.removeprefix('project:')}: {entry['geo_precision']} precision; "
                         f"[source]({entry['url']}). {entry.get('precision_note', '')}")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "geocode_review.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Projects: {len(projects)}; unresolved: {len(unresolved)}; cached location entries: {len(cache)}.")


if __name__ == "__main__":
    main()
