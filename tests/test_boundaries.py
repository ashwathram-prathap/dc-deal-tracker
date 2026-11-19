"""Check the small embedded reference map independently from research coordinates."""

import json

from scripts.prepare_boundaries import LICENSE_URL, OUTPUT_PATH, PROVINCES, SOURCE_URL, simplify_ring


def test_boundary_asset_covers_canada_with_closed_rings():
    """Missing territories, collapsed rings or oversized assets must fail offline."""
    assert OUTPUT_PATH.stat().st_size < 300000
    boundaries = json.loads(OUTPUT_PATH.read_text())
    assert boundaries["type"] == "FeatureCollection"
    assert boundaries["source_url"] == SOURCE_URL
    assert boundaries["license_url"] == LICENSE_URL
    assert boundaries["license"] == "Public domain"
    assert len(boundaries["source_sha256"]) == 64
    features = boundaries["features"]
    assert len(features) == 13
    assert {item["properties"]["province"] for item in features} == PROVINCES
    for feature in features:
        assert feature["properties"]["name"]
        geometry = feature["geometry"]
        assert geometry["type"] in {"Polygon", "MultiPolygon"}
        polygons = geometry["coordinates"]
        if geometry["type"] == "Polygon":
            polygons = [polygons]
        for polygon in polygons:
            for ring in polygon:
                assert ring[0] == ring[-1]
                assert len({tuple(point) for point in ring}) >= 3
                for longitude, latitude in ring:
                    assert -142 < longitude < -52
                    assert 41 < latitude < 84


def test_grid_simplification_keeps_shared_edges_and_closure():
    """Neighbours round the same shared coordinates identically in either direction."""
    ring = [[-100.00001, 50.00001], [-100.00002, 50.00002],
            [-100, 51], [-99, 51], [-100.00001, 50.00001]]
    simplified = simplify_ring(ring)
    assert simplified == [[-100, 50], [-100, 51], [-99, 51], [-100, 50]]
    assert simplify_ring(list(reversed(ring))) == list(reversed(simplified))


def test_small_island_is_not_lost_to_rounding():
    """An island smaller than the display grid still keeps a valid original ring."""
    ring = [[-100, 50], [-100.0001, 50.0001], [-100.0002, 50], [-100, 50]]
    assert simplify_ring(ring) == ring
