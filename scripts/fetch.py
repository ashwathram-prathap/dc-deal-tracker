"""Fetch public pages politely, with robots checks and a persistent URL cache."""

import argparse
import hashlib
import json
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import requests

from scripts.schema import ROOT


USER_AGENT = "dc-deal-tracker/0.1 (student research project)"
TIMEOUT = 20
DOMAIN_DELAY = 2.0


def url_key(url):
    """Give every exact URL a stable filename without unsafe path characters."""
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def write_json(path, value):
    """Keep machine-readable cache metadata alongside downloaded bytes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)


class Fetcher:
    """Use sequential requests; the disk clock also respects earlier runs."""

    def __init__(self, cache_dir=None, refresh=False):
        """Reuse snapshots by default; refresh is an explicit user choice."""
        self.cache_dir = Path(cache_dir or ROOT / "cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.refresh = refresh
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        self.seen = {}
        self.robots = {}
        self.clock_path = self.cache_dir / "request_times.json"
        self.last_request = {}
        if self.clock_path.exists():
            self.last_request = json.loads(self.clock_path.read_text(encoding="utf-8"))

    def wait_for_domain(self, url, delay):
        """Space request starts by at least two seconds, including redirects."""
        domain = urlsplit(url).hostname
        previous = self.last_request.get(domain, 0)
        wait = previous + max(DOMAIN_DELAY, delay) - time.time()
        if wait > 0:
            time.sleep(wait)
        self.last_request[domain] = time.time()
        write_json(self.clock_path, self.last_request)

    def request_once(self, url, delay=DOMAIN_DELAY):
        """Cache successes and failures; never retry or follow redirects here."""
        if url in self.seen:
            return self.seen[url]
        key = url_key(url)
        metadata_path = self.cache_dir / f"{key}.json"
        body_path = self.cache_dir / f"{key}.body"
        if metadata_path.exists() and body_path.exists() and not self.refresh:
            result = (json.loads(metadata_path.read_text(encoding="utf-8")), body_path.read_bytes())
            self.seen[url] = result
            return result
        self.wait_for_domain(url, delay)
        metadata = {
            "url": url, "accessed_date": date.today().isoformat(),
            "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
            "status_code": None, "content_type": "", "encoding": "utf-8",
            "location": "", "error": "",
        }
        body = b""
        try:
            response = self.session.get(url, timeout=TIMEOUT, allow_redirects=False)
            body = response.content
            metadata.update({
                "status_code": response.status_code,
                "content_type": response.headers.get("Content-Type", ""),
                "encoding": response.encoding or "utf-8",
                "location": response.headers.get("Location", ""),
            })
            if response.status_code >= 400:
                metadata["error"] = f"HTTP {response.status_code}"
        except requests.RequestException as error:
            metadata["error"] = str(error)
        body_path.write_bytes(body)
        write_json(metadata_path, metadata)
        result = metadata, body
        self.seen[url] = result
        return result

    def robot_rules(self, url):
        """Cache robots.txt and fail closed on access errors other than 404/410."""
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin in self.robots:
            return self.robots[origin]
        robot_url = origin + "/robots.txt"
        for unused in range(6):
            metadata, body = self.request_once(robot_url)
            if metadata["status_code"] in {301, 302, 303, 307, 308} and metadata["location"]:
                robot_url = urljoin(robot_url, metadata["location"])
                if urlsplit(robot_url).scheme not in {"http", "https"}:
                    break
                continue
            break
        parser = RobotFileParser()
        status = metadata["status_code"]
        if status in {404, 410}:
            parser.parse(["User-agent: *", "Allow: /"])
            error = ""
        elif status == 200:
            parser.parse(body.decode("utf-8", errors="replace").splitlines())
            error = ""
        else:
            parser.parse(["User-agent: *", "Disallow: /"])
            error = f"robots.txt unavailable ({metadata['error'] or status})"
        delay = parser.crawl_delay(USER_AGENT) or DOMAIN_DELAY
        rate = parser.request_rate(USER_AGENT)
        if rate and rate.requests:
            delay = max(delay, rate.seconds / rate.requests)
        result = parser, max(delay, DOMAIN_DELAY), error
        self.robots[origin] = result
        return result

    def fetch(self, url):
        """Check each redirect destination's robots policy before fetching it."""
        current = url
        for unused in range(6):
            parts = urlsplit(current)
            if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username:
                return {"url": url, "error": "invalid public HTTP(S) URL"}, b""
            parser, delay, error = self.robot_rules(current)
            if error or not parser.can_fetch(USER_AGENT, current):
                return {"url": url, "error": error or "robots.txt disallows this URL"}, b""
            metadata, body = self.request_once(current, delay)
            if metadata["status_code"] in {301, 302, 303, 307, 308}:
                if not metadata["location"]:
                    return {**metadata, "error": "redirect without Location"}, b""
                current = urljoin(current, metadata["location"])
                continue
            return {**metadata, "original_url": url, "final_url": current}, body
        return {"url": url, "error": "too many redirects"}, b""


def main():
    """Fetch a research lead and save its extracted text for manual reading."""
    from scripts.check_sources import load_source

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="+")
    args = parser.parse_args()
    fetcher = Fetcher()
    for url in args.urls:
        metadata, text, error = load_source(url, fetcher)
        if error:
            print(f"UNREACHABLE {url}: {error}")
            continue
        path = fetcher.cache_dir / f"{url_key(url)}.txt"
        print(f"OK {url}\n  {path} ({len(text)} text characters; fetched {metadata['accessed_date']})")


if __name__ == "__main__":
    main()
