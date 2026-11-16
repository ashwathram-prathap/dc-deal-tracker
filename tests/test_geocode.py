"""Reject geocoding guesses and preserve the service's original coordinates."""

from scripts.geocode import choose_city, geocode_projects


def city_result(osm_id=1, province="CA-QC"):
    """Return a synthetic municipal result with province and country checks."""
    return {"name": "Montréal", "type": "administrative", "osm_type": "relation", "osm_id": osm_id,
            "lat": "45.50001", "lon": "-73.50002", "display_name": "Montréal, Québec, Canada",
            "address": {"city": "Montréal", "ISO3166-2-lvl4": province, "country_code": "ca"}}


def test_city_selection():
    """Accept accents but reject the wrong province or ambiguous results."""
    assert choose_city([city_result()], "Montreal", "QC")["osm_id"] == 1
    assert choose_city([city_result(province="CA-ON")], "Montreal", "QC") is None
    assert choose_city([city_result(1), city_result(2)], "Montreal", "QC") is None
    assert choose_city([], "Montreal", "QC") is None


def test_cache_and_unknowns():
    """Cached municipality points are reused; unknown cities remain blank."""
    projects = [{"project_id": "P001", "city": "Montreal", "province": "QC", "lat": "", "lon": "", "geo_precision": ""},
                {"project_id": "P002", "city": "", "province": "QC", "lat": "45.5", "lon": "-73.5", "geo_precision": "city"}]
    cache = {"Montreal, QC, Canada": {"status": "resolved", "lat": "45.50001", "lon": "-73.50002"}}
    unresolved = geocode_projects(projects, cache, None)
    assert projects[0]["lat"] == "45.50001"
    assert projects[0]["geo_precision"] == "city"
    assert projects[1]["lat"] == ""
    assert projects[1]["lon"] == ""
    assert projects[1]["geo_precision"] == ""
    assert unresolved == [("P002", "Missing reported city or province.")]
