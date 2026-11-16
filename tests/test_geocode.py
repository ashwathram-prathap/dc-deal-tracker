"""Reject location guesses and check cached API/offline paths without network."""

import json
from io import BytesIO
from zipfile import ZipFile

from scripts.geocode import choose_city, choose_province, geocode_projects, lookup_city
from scripts.geonames import choose_place, read_places, resolve_offline


def city_result(osm_id=1, province="CA-QC"):
    """Return a synthetic municipal result with province and country checks."""
    return {"name": "Montréal", "type": "administrative", "osm_type": "relation", "osm_id": osm_id,
            "lat": "45.50001", "lon": "-73.50002", "display_name": "Montréal, Québec, Canada",
            "address": {"city": "Montréal", "ISO3166-2-lvl4": province, "country_code": "ca"}}


def project(pid="P001", city="Montreal", province="QC"):
    """A minimal row starts without a marker."""
    return {"project_id": pid, "city": city, "province": province,
            "lat": "", "lon": "", "geo_precision": ""}


class ApiFixture:
    """The authorized endpoint uses the shared cached request method."""

    def __init__(self, results=None, status=200):
        """Keep calls observable and return only local fixture bytes."""
        self.results = results if results is not None else [city_result()]
        self.status = status
        self.calls = []

    def request_once(self, url):
        """Simulate the low-level API call; no network access is available."""
        self.calls.append(url)
        return {"status_code": self.status, "accessed_date": "2026-11-16"}, json.dumps(self.results).encode()


def test_city_selection():
    """Accept accents, reject wrong provinces, ambiguity and invalid coordinates."""
    assert choose_city([city_result()], "Montreal", "QC")["osm_id"] == 1
    assert choose_city([city_result(province="CA-ON")], "Montreal", "QC") is None
    assert choose_city([city_result(1), city_result(2)], "Montreal", "QC") is None
    assert choose_city([], "Montreal", "QC") is None
    bad = city_result()
    bad["lat"] = "NaN"
    assert choose_city([bad], "Montreal", "QC") is None


def test_cached_city_and_province():
    """Repeated cities share one query; province-only rows have coarse markers."""
    projects = [project(), project("P002"), project("P003", city="")]
    cache = {"Quebec, Canada": {"status": "resolved", "lat": "52", "lon": "-71", "geo_precision": "province"}}
    fetcher = ApiFixture()
    assert geocode_projects(projects, cache, fetcher) == []
    assert len(fetcher.calls) == 1
    assert projects[0]["lat"] == projects[1]["lat"] == "45.50001"
    assert projects[2]["geo_precision"] == "province"
    assert geocode_projects(projects, cache, None) == []


def test_province_selection():
    """A capital-city result cannot substitute for the province."""
    result = city_result()
    result.update(name="Québec", addresstype="state")
    assert choose_province([result], "QC") == result
    result["addresstype"] = "city"
    assert choose_province([result], "QC") is None


def test_policy_migration_and_api_refusal():
    """Replace the old crawler denial once; stop requests after HTTP refusal."""
    cache = {"Montreal, QC, Canada": {"status": "unresolved", "reason": "robots.txt disallows this URL"}}
    projects = [project(), project("P002", "Toronto", "ON")]
    fetcher = ApiFixture(status=403)
    assert len(geocode_projects(projects, cache, fetcher)) == 2
    assert len(fetcher.calls) == 1
    assert "previous_policy_result" in cache["Montreal, QC, Canada"]
    geocode_projects(projects, cache, fetcher)
    assert len(fetcher.calls) == 1


def test_bad_api_response_and_redirect():
    """Unexpected JSON and redirects do not become coordinates or new requests."""
    assert lookup_city("Montreal", "QC", ApiFixture({"error": "fixture"}))["status"] == "unresolved"
    assert lookup_city("Montreal", "QC", ApiFixture(status=302))["status"] == "unresolved"


def test_budget_unknowns_and_site_preservation(monkeypatch):
    """Limit new API queries while preserving a previously sourced site point."""
    monkeypatch.setattr("scripts.geocode.MAX_NEW_LOOKUPS", 1)
    site = project("P004")
    site.update(lat="45.1", lon="-73.1", geo_precision="site")
    projects = [project(), project("P002", "Toronto", "ON"), project("P003", province=""), site]
    fetcher = ApiFixture()
    unresolved = geocode_projects(projects, {}, fetcher)
    assert [pid for pid, reason in unresolved] == ["P002", "P003"]
    assert len(fetcher.calls) == 1
    assert site["geo_precision"] == "site" and site["lat"] == "45.1"


def geonames_zip():
    """Create a tiny country dump with the real tab-delimited column contract."""
    rows = []
    for identifier, name, code, lat, lon in [
        ("1", "Quebec", "ADM1", "52", "-71"),
        ("2", "Montréal", "ADM2", "45.5", "-73.6"),
        ("3", "Montreal", "PPL", "45.51", "-73.61"),
    ]:
        row = [""] * 19
        row[0:8] = [identifier, name, name, "", lat, lon, "A" if code.startswith("ADM") else "P", code]
        row[8], row[10], row[18] = "CA", "10", "2026-01-01"
        rows.append("\t".join(row))
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        archive.writestr("CA.txt", "\n".join(rows))
    return output.getvalue()


def test_offline_selection_and_ambiguity():
    """Prefer the municipality, require the province, and reject ambiguous names."""
    places = read_places(geonames_zip())
    assert choose_place(places, "Montreal", "QC")["geoname_id"] == "2"
    assert choose_place(places, "Montreal", "ON") is None
    assert choose_place(places, "", "QC")["geoname_id"] == "1"
    duplicate = dict(places[1], geoname_id="4")
    assert choose_place(places + [duplicate], "Montreal", "QC") is None


def test_offline_provenance():
    """A fallback retains the failed API attempt and the chosen GeoNames ID."""
    class DumpFixture:
        """Serve a synthetic zip via the robots-respecting fetch interface."""

        def fetch(self, url):
            """Return the same downloaded snapshot for the entire batch."""
            return {"accessed_date": "2026-11-16"}, geonames_zip()

    projects = [project()]
    cache = {"Montreal, QC, Canada": {"status": "unresolved", "reason": "fixture no match"}}
    resolve_offline(projects, cache, DumpFixture())
    assert geocode_projects(projects, cache, None) == []
    entry = cache["Montreal, QC, Canada"]
    assert entry["geoname_id"] == "2" and entry["provider"] == "geonames"
    assert entry["previous_api_result"]["reason"] == "fixture no match"


def test_boundary_preference_and_quebec_name():
    """Distinguish duplicate representations from two different municipalities."""
    boundary = city_result()
    point = dict(city_result(2), osm_type="way", type="city")
    assert choose_city([boundary, point], "Montreal", "QC") == boundary
    quebec = dict(city_result(), name="Québec", addresstype="city")
    quebec["address"] = dict(quebec["address"], city="Québec")
    assert choose_city([quebec], "Québec City", "QC") == quebec
    quebec["addresstype"] = "state"
    assert choose_city([quebec], "Québec City", "QC") is None


def test_project_map_fallback_does_not_leak_to_other_projects():
    """A source-map point belongs to one project, not every site in that city."""
    projects = [project(), project("P002")]
    cache = {"project:P001": {"status": "resolved", "lat": "45.1", "lon": "-73.1", "geo_precision": "city"}}
    geocode_projects(projects, cache, ApiFixture())
    assert projects[0]["lat"] == "45.1"
    assert projects[1]["lat"] == "45.50001"
