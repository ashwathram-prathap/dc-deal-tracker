"""Test cache reuse, robots enforcement, redirects and pacing without HTTP."""

from types import SimpleNamespace

import requests

from scripts.fetch import Fetcher, USER_AGENT


def fake_get(pages, calls):
    """Build a strict fake endpoint map: unexpected requests fail the test."""
    def get(url, **kwargs):
        """Record request options and serve fixture bytes."""
        calls.append((url, kwargs))
        status, body, headers = pages[url]
        return SimpleNamespace(status_code=status, content=body, headers=headers, encoding="utf-8")
    return get


def test_robots_and_cache(tmp_path, monkeypatch):
    """A second Fetcher instance must reuse cached robots and page content."""
    calls = []
    pages = {
        "https://example.com/robots.txt": (200, b"User-agent: *\nDisallow: /private", {}),
        "https://example.com/public": (200, b"Public page", {"Content-Type": "text/html"}),
    }
    monkeypatch.setattr("scripts.fetch.time.sleep", lambda delay: None)
    first = Fetcher(tmp_path)
    monkeypatch.setattr(first.session, "get", fake_get(pages, calls))
    assert first.session.headers["User-Agent"] == USER_AGENT
    assert first.fetch("https://example.com/public")[1] == b"Public page"
    assert first.fetch("https://example.com/private")[0]["error"] == "robots.txt disallows this URL"
    second = Fetcher(tmp_path)
    monkeypatch.setattr(second.session, "get", fake_get({}, calls))
    assert second.fetch("https://example.com/public")[1] == b"Public page"
    assert len(calls) == 2
    assert all(options == {"timeout": 20, "allow_redirects": False} for url, options in calls)


def test_redirect_checks_destination_robots(tmp_path, monkeypatch):
    """Redirects cannot silently bypass another host's access rules."""
    calls = []
    pages = {
        "https://first.example/robots.txt": (404, b"", {}),
        "https://first.example/page": (302, b"", {"Location": "https://second.example/blocked"}),
        "https://second.example/robots.txt": (200, b"User-agent: *\nDisallow: /", {}),
    }
    monkeypatch.setattr("scripts.fetch.time.sleep", lambda delay: None)
    fetcher = Fetcher(tmp_path)
    monkeypatch.setattr(fetcher.session, "get", fake_get(pages, calls))
    assert "disallows" in fetcher.fetch("https://first.example/page")[0]["error"]
    assert len(calls) == 3


def test_network_failure_is_cached(tmp_path, monkeypatch):
    """A robots timeout stops page access and is not retried implicitly."""
    calls = []

    def timeout(url, **kwargs):
        """Simulate an unavailable server without waiting 20 seconds."""
        calls.append(url)
        raise requests.Timeout("fixture timeout")

    fetcher = Fetcher(tmp_path)
    monkeypatch.setattr(fetcher.session, "get", timeout)
    assert "robots.txt unavailable" in fetcher.fetch("https://example.com/page")[0]["error"]
    assert "robots.txt unavailable" in fetcher.fetch("https://example.com/page")[0]["error"]
    assert len(calls) == 1


def test_domain_delay_persists_across_runs(tmp_path, monkeypatch):
    """Separate commands still wait before accessing the same domain."""
    waits = []
    monkeypatch.setattr("scripts.fetch.time.time", lambda: 100.0)
    monkeypatch.setattr("scripts.fetch.time.sleep", waits.append)
    first = Fetcher(tmp_path)
    first.wait_for_domain("https://example.com/one", 2)
    second = Fetcher(tmp_path)
    second.wait_for_domain("https://example.com/two", 2)
    second.wait_for_domain("https://different.example/page", 2)
    assert waits == [2.0]
