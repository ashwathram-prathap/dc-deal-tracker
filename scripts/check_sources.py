"""Match evidence quotes to cached public pages and report every exception."""

import argparse
import re
import unicodedata
from collections import Counter
from io import BytesIO
from pathlib import Path

from bs4 import BeautifulSoup
from pypdf import PdfReader
from rapidfuzz import fuzz

from scripts.common import read_csv, write_csv
from scripts.fetch import Fetcher, url_key, write_json
from scripts.schema import DATA_DIR, ROOT


def extract_text(body, content_type="text/html", encoding="utf-8"):
    """Extract PDF text or readable HTML, excluding scripts and hidden text."""
    if "pdf" in content_type.lower() or body.startswith(b"%PDF"):
        reader = PdfReader(BytesIO(body))
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        return "\n".join(pages)
    # Parse bytes so a page's own charset declaration wins over HTTP defaults.
    soup = BeautifulSoup(body, "html.parser")
    for element in soup(["script", "style", "noscript", "template", "svg", "head"]):
        element.decompose()
    for element in soup.select('[hidden], [aria-hidden="true"]'):
        element.decompose()
    return soup.get_text(" ", strip=True)


def normalize(text):
    """Ignore typography and whitespace, while preserving words and numbers."""
    text = unicodedata.normalize("NFKC", text).lower()
    translations = str.maketrans({
        "‘": "'", "’": "'", "‚": "'", "“": '"', "”": '"',
        "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-",
        "\u00ad": "",
    })
    return re.sub(r"\s+", " ", text.translate(translations)).strip()


def match_quote(quote, page_text):
    """An exact normalized substring is verified; fuzzy is only a lead."""
    quote = normalize(quote)
    page_text = normalize(page_text)
    if not quote or not page_text:
        return "not_found"
    if quote in page_text:
        return "verified"
    # A short error page must not match a fragment of a much longer quote.
    if len(page_text) >= len(quote) and fuzz.partial_ratio(quote, page_text) >= 90:
        return "fuzzy"
    return "not_found"


def load_source(url, fetcher):
    """Return the text and a reason when fetching or PDF parsing fails."""
    metadata, body = fetcher.fetch(url)
    if metadata.get("error"):
        return metadata, "", metadata["error"]
    try:
        text = extract_text(body, metadata.get("content_type", ""), metadata.get("encoding", "utf-8"))
    except Exception as error:
        # Broken PDFs must become review items, not prevent other source checks.
        return metadata, "", f"text extraction failed: {error}"
    text_path = fetcher.cache_dir / f"{url_key(url)}.txt"
    text_path.write_text(text, encoding="utf-8")
    return metadata, text, ""


def check_evidence(rows, fetcher):
    """Fetch each unique source once and update statuses without inventing access dates."""
    sources = {}
    reasons = {}
    for item in rows:
        url = item["source_url"]
        if url not in sources:
            metadata, page_text, error = load_source(url, fetcher)
            sources[url] = {"metadata": metadata, "text": page_text, "error": error}
        source = sources[url]
        if source["error"]:
            item["check_status"] = "unreachable"
            reasons[item["evidence_id"]] = source["error"]
        else:
            item["check_status"] = match_quote(item["quote"], source["text"])
            item["accessed_date"] = source["metadata"]["accessed_date"]
            if item["check_status"] != "verified":
                reasons[item["evidence_id"]] = "Check the quotation and the claim against the source."
    return sources, reasons


def verification_counts(rows):
    """Keep exact matches distinct from the broader M1 acceptance threshold."""
    counts = Counter(item["check_status"] for item in rows)
    total = len(rows)
    verified = counts["verified"]
    accepted = verified + counts["fuzzy"]
    return {
        "evidence_rows": total, "counts": dict(sorted(counts.items())),
        "verified_percent": 100 * verified / total if total else None,
        "verified_or_fuzzy_percent": 100 * accepted / total if total else None,
        "manual_check_rows": total - verified,
    }


def write_manual_report(path, rows, reasons):
    """List every non-verified row, including fuzzy matches, for human review."""
    pending = [item for item in rows if item["check_status"] != "verified"]
    lines = [
        "# Evidence requiring manual review", "",
        f"Evidence rows requiring review: {len(pending)}", "",
        "Includes fuzzy, not_found, unreachable, and unchecked rows. Exact text",
        "matches do not prove that a quote supports a field or is still current.", "",
    ]
    if not pending:
        lines.append("No automatic quote-check exceptions. Human review of claims is still pending.")
    for item in pending:
        lines.extend([
            f"## {item['evidence_id']} — {item['record_id']} / {item['field']}", "",
            f"- Status: {item['check_status']}", f"- Recorded value: {item['value']}",
            f"- Source: <{item['source_url']}>", f"- Accessed: {item['accessed_date']}",
            f"- Reason: {reasons.get(item['evidence_id'], 'Not checked.')}", "",
            f"> {item['quote']}", "",
        ])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    """Check sources and save both a human report and a fetch manifest."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "out")
    parser.add_argument("--cache-dir", type=Path, default=ROOT / "cache")
    parser.add_argument("--refresh", action="store_true", help="explicitly replace cached snapshots with new requests")
    args = parser.parse_args()
    rows = read_csv(args.data_dir / "evidence.csv", "evidence")
    sources, reasons = check_evidence(rows, Fetcher(args.cache_dir, args.refresh))
    write_csv(args.data_dir / "evidence.csv", "evidence", rows)
    write_manual_report(args.out_dir / "manual_check.md", rows, reasons)
    counts = verification_counts(rows)
    manifest = {}
    for url, source in sources.items():
        manifest[url] = {"metadata": source["metadata"], "error": source["error"]}
    write_json(args.out_dir / "source_checks.json", {**counts, "sources": manifest})
    print(f"Evidence rows: {counts['evidence_rows']}; statuses: {counts['counts']}")
    if rows:
        print(f"Verified: {counts['verified_percent']:.1f}%; verified or fuzzy: {counts['verified_or_fuzzy_percent']:.1f}%")
    else:
        print("Verification percentage: N/A (no evidence).")
    print(f"Manual-check rows: {counts['manual_check_rows']}; see {args.out_dir / 'manual_check.md'}")


if __name__ == "__main__":
    main()
