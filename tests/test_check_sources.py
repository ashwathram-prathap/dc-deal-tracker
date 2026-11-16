"""Verify matching and exception accounting against saved text, offline."""

from pathlib import Path
from io import BytesIO

from pypdf import PdfWriter

from scripts.check_sources import (
    check_evidence, extract_text, load_source, match_quote, normalize,
    verification_counts, write_manual_report,
)


FIXTURE = Path(__file__).parent / "fixtures" / "source.html"


def test_public_aes_pdf():
    """Public PDFs can use AES with an empty reading password, like E0177."""
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    writer.encrypt(user_password="", owner_password="fixture-owner", algorithm="AES-256")
    output = BytesIO()
    writer.write(output)
    assert extract_text(output.getvalue(), "application/pdf") == ""


def test_normalization():
    """Typography changes must not change the underlying number or words."""
    assert normalize('  The Centre’s\n“21 MW” — ready\u00a0now. ') == 'the centre\'s "21 mw" - ready now.'
    assert normalize("21 MW") != normalize("210 MW")


def test_extract_visible_text():
    """Scripts, metadata and explicitly hidden content cannot verify a fact."""
    text = extract_text(FIXTURE.read_bytes())
    assert "21 MW" in text
    for hidden in ("999 MW", "Secret fixture", "Decorative fixture", "Do not match metadata"):
        assert hidden not in text


def test_page_charset_beats_http_default():
    """A UTF-8 page must not become garbled under a default HTTP encoding."""
    body = '<html><head><meta charset="utf-8"></head><body>Montréal — Québec</body></html>'.encode()
    assert extract_text(body, "text/html", "ISO-8859-1") == "Montréal — Québec"


def test_unreadable_pdf_becomes_review_item(tmp_path):
    """A PDF parser failure must not crash the evidence-checking run."""
    class BrokenPdfFetcher:
        """Serve a malformed public-PDF fixture without any network access."""

        cache_dir = tmp_path

        def fetch(self, url):
            """Return bytes that cannot be parsed as a PDF."""
            return {"content_type": "application/pdf", "accessed_date": "2026-11-16"}, b"%PDF-broken"

    metadata, text, error = load_source("https://example.com/fixture.pdf", BrokenPdfFetcher())
    assert text == ""
    assert error.startswith("text extraction failed:")
    assert metadata["accessed_date"] == "2026-11-16"


def test_exact_fuzzy_and_not_found():
    """A near-match is kept distinct from an exact normalized match."""
    text = extract_text(FIXTURE.read_bytes())
    assert match_quote("The centre's first phase offers 21 MW of power - now available.", text) == "verified"
    assert match_quote("The centre's first phase offers 22 MW of power - now available.", text) == "fuzzy"
    assert match_quote("An unrelated airport opens a new terminal in another country.", text) == "not_found"
    assert match_quote("", text) == "not_found"
    assert match_quote("Lots of unavailable text on the other page", "other page") == "not_found"


def test_fetch_once_and_preserve_date(tmp_path):
    """Repeated citations reuse one page and retain its real fetch date."""
    class FixtureFetcher:
        """Return a saved page rather than making a network request."""

        def __init__(self):
            """Track unique reads for the assertion below."""
            self.calls = []
            self.cache_dir = tmp_path

        def fetch(self, url):
            """Return an older snapshot to catch false current-date stamping."""
            self.calls.append(url)
            return {"accessed_date": "2025-01-02", "content_type": "text/html"}, FIXTURE.read_bytes()

    rows = []
    for index in range(2):
        rows.append({"evidence_id": f"E{index + 1:04d}", "source_url": "https://example.com/fixture",
                     "quote": "21 MW of power", "accessed_date": "2026-11-16", "check_status": "unchecked"})
    fetcher = FixtureFetcher()
    check_evidence(rows, fetcher)
    assert len(fetcher.calls) == 1
    assert all(row["check_status"] == "verified" for row in rows)
    assert all(row["accessed_date"] == "2025-01-02" for row in rows)


def test_manual_report_includes_fuzzy(tmp_path):
    """The M1 90% threshold must not hide fuzzy rows from manual review."""
    rows = []
    for index, status in enumerate(("verified", "fuzzy", "not_found", "unreachable", "unchecked")):
        rows.append({"evidence_id": f"E{index + 1:04d}", "record_id": "P001", "field": "name",
                     "value": "Fixture Centre", "source_url": "https://example.com/fixture", "quote": "Fixture Centre",
                     "accessed_date": "2026-11-16", "check_status": status})
    counts = verification_counts(rows)
    assert counts["verified_percent"] == 20
    assert counts["verified_or_fuzzy_percent"] == 40
    assert counts["manual_check_rows"] == 4
    path = tmp_path / "manual_check.md"
    write_manual_report(path, rows, {})
    text = path.read_text()
    assert "E0001" not in text
    assert text.count("## E") == 4
    assert verification_counts([])["verified_percent"] is None
