"""Resolve reported municipalities with Nominatim; leave uncertain rows blank."""

import argparse
import json
import unicodedata
from pathlib import Path
from urllib.parse import urlencode

from scripts.common import read_csv, write_csv
from scripts.fetch import Fetcher, write_json
from scripts.schema import DATA_DIR, ROOT


def comparable_name(value):
    """Compare accented and unaccented place spellings without moving a place."""
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    return "".join(character for character in decomposed if not unicodedata.combining(character))


def choose_city(results, city, province):
    """Accept one matching municipality in the reported Canadian province."""
    matches = {}
    for result in results:
        address = result.get("address", {})
        if address.get("country_code") != "ca":
            continue
        if f"CA-{province}" not in address.values():
            continue
        if result.get("type") not in {"administrative", "city", "town", "village", "municipality"}:
            continue
        names = [result.get("name", "")]
        for field in ("city", "town", "village", "municipality", "county"):
            names.append(address.get(field, ""))
        if comparable_name(city) not in [comparable_name(name) for name in names]:
            continue
        matches[(result.get("osm_type"), result.get("osm_id"))] = result
    if len(matches) != 1:
        return None
    return next(iter(matches.values()))


def lookup_city(city, province, fetcher):
    """Use a bounded, cached query; the shared two-second delay exceeds 1/sec."""
    query = f"{city}, {province}, Canada"
    params = {
        "q": query, "format": "jsonv2", "addressdetails": 1,
        "countrycodes": "ca", "limit": 5,
    }
    url = "https://nominatim.openstreetmap.org/search?" + urlencode(params)
    metadata, body = fetcher.fetch(url)
    entry = {"query": query, "url": url, "accessed_date": metadata.get("accessed_date", ""), "status": "unresolved"}
    if metadata.get("error"):
        entry["reason"] = metadata["error"]
        return entry
    try:
        results = json.loads(body)
        selected = choose_city(results, city, province)
    except (ValueError, TypeError, AttributeError):
        entry["reason"] = "Nominatim returned an invalid result."
        return entry
    if selected is None:
        entry["reason"] = "No unique municipality matched the city, province, and country."
    else:
        entry.update({
            "status": "resolved", "lat": selected["lat"], "lon": selected["lon"],
            "display_name": selected["display_name"], "osm_type": selected["osm_type"],
            "osm_id": selected["osm_id"], "geo_precision": "city",
        })
    return entry


def geocode_projects(projects, cache, fetcher):
    """Reuse city queries, preserve site coordinates, and report unresolved rows."""
    unresolved = []
    for project in projects:
        if project["geo_precision"] == "site" and project["lat"] and project["lon"]:
            continue
        city, province = project["city"], project["province"]
        if not city or not province:
            project["lat"] = ""
            project["lon"] = ""
            project["geo_precision"] = ""
            unresolved.append((project["project_id"], "Missing reported city or province."))
            continue
        query = f"{city}, {province}, Canada"
        if query not in cache:
            cache[query] = lookup_city(city, province, fetcher)
        entry = cache[query]
        if entry["status"] == "resolved":
            project["lat"] = entry["lat"]
            project["lon"] = entry["lon"]
            project["geo_precision"] = "city"
        else:
            project["lat"] = ""
            project["lon"] = ""
            project["geo_precision"] = ""
            unresolved.append((project["project_id"], entry.get("reason", "Unresolved.")))
    return unresolved


def main():
    """Write coordinates, their provenance cache, and an unresolved report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "out")
    args = parser.parse_args()
    cache_path = args.data_dir / "geocode_cache.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    projects = read_csv(args.data_dir / "projects.csv", "projects")
    unresolved = geocode_projects(projects, cache, Fetcher())
    write_json(cache_path, cache)
    write_csv(args.data_dir / "projects.csv", "projects", projects)
    lines = ["# Geocoding review", "", f"Unresolved projects: {len(unresolved)}", "",
             "Coordinates are municipality reference points, not data-centre sites.",
             "Data © OpenStreetMap contributors (ODbL): https://www.openstreetmap.org/copyright", ""]
    for project_id, reason in unresolved:
        lines.append(f"- {project_id}: {reason}")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "geocode_review.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Projects: {len(projects)}; unresolved: {len(unresolved)}; cached municipalities: {len(cache)}.")


if __name__ == "__main__":
    main()
