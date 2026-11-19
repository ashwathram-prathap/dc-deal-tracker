"""Prepare Canada's public-domain admin-1 map once; normal builds stay offline."""

import hashlib
import json

from scripts.fetch import Fetcher
from scripts.schema import ROOT


SOURCE_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/"
    "geojson/ne_50m_admin_1_states_provinces.geojson"
)
LICENSE_URL = "https://www.naturalearthdata.com/about/terms-of-use/"
PROVINCES = {"AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT"}
OUTPUT_PATH = ROOT / "data" / "canada_provinces.geojson"


def simplify_ring(ring):
    """Use a shared 0.001-degree grid without independently moving shared borders."""
    points = []
    for longitude, latitude in ring:
        point = [round(longitude, 3), round(latitude, 3)]
        if not points or point != points[-1]:
            points.append(point)
    if points and points[-1] != points[0]:
        points.append(points[0])
    # Retain tiny islands if rounding would collapse their polygon.
    if len({tuple(point) for point in points}) < 3:
        return ring
    return points


def simplify_geometry(geometry):
    """Preserve polygon parts and holes while reducing coordinate precision."""
    polygons = geometry["coordinates"]
    if geometry["type"] == "Polygon":
        polygons = [polygons]
    elif geometry["type"] != "MultiPolygon":
        raise ValueError("Expected province polygons, not another geometry type.")
    simplified = []
    for polygon in polygons:
        simplified.append([simplify_ring(ring) for ring in polygon])
    if geometry["type"] == "Polygon":
        simplified = simplified[0]
    return {"type": geometry["type"], "coordinates": simplified}


def prepare_boundaries(document, metadata, source_bytes):
    """Keep the 13 Canadian divisions and the provenance needed to audit this asset."""
    features = []
    for feature in document["features"]:
        properties = feature["properties"]
        if properties["admin"] != "Canada":
            continue
        features.append({
            "type": "Feature",
            "properties": {"province": properties["postal"], "name": properties["name"]},
            "geometry": simplify_geometry(feature["geometry"]),
        })
    codes = {feature["properties"]["province"] for feature in features}
    if codes != PROVINCES or len(features) != 13:
        raise ValueError("Expected all 10 provinces and 3 territories exactly once.")
    features.sort(key=lambda feature: feature["properties"]["province"])
    return {
        "type": "FeatureCollection",
        "source": "Natural Earth 1:50m admin-1 states and provinces, version 5.1.2",
        "source_url": SOURCE_URL,
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "accessed_date": metadata["accessed_date"],
        "license": "Public domain",
        "license_url": LICENSE_URL,
        "simplification": "Keep Canada and name/postal code; round coordinates to 3 decimals; remove consecutive duplicate vertices. Preserve parts and holes. Display only, not surveyed boundaries.",
        "features": features,
    }


def main():
    """Use the polite cached fetcher; never download boundaries during make build."""
    metadata, body = Fetcher().fetch(SOURCE_URL)
    if metadata.get("error"):
        raise ValueError(metadata["error"])
    boundaries = prepare_boundaries(json.loads(body), metadata, body)
    text = json.dumps(boundaries, ensure_ascii=False, separators=(",", ":")) + "\n"
    size = len(text.encode("utf-8"))
    if size >= 300000:
        raise ValueError("Boundary asset exceeds the 300 KB display budget.")
    OUTPUT_PATH.write_text(text, encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}: 13 divisions, {size:,} bytes.")


if __name__ == "__main__":
    main()
