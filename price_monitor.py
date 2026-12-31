#!/usr/bin/env python3
"""Monitor a public product page and record price / stock changes to CSV.

Standard library only, so it runs anywhere Python 3.10+ runs.
Demo target: books.toscrape.com, a site built for scraping practice.
"""
import argparse
import csv
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

DEFAULT_URL = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
FIELDS = ["checked_at_utc", "title", "price_gbp", "in_stock", "url"]


class ProductParser(HTMLParser):
    """Pull the <h1> title, the price_color element and stock text."""

    def __init__(self):
        super().__init__()
        self.title = ""
        self.price = ""
        self.stock = ""
        self._capture = None

    def handle_starttag(self, tag, attrs):
        classes = dict(attrs).get("class", "")
        if tag == "h1":
            self._capture = "title"
        elif "price_color" in classes:
            self._capture = "price"
        elif "availability" in classes:
            self._capture = "stock"

    def handle_endtag(self, tag):
        if tag in ("h1", "p"):
            self._capture = None

    def handle_data(self, data):
        text = data.strip()
        if not text or not self._capture:
            return
        if self._capture == "title":
            self.title += text
        elif self._capture == "price":
            self.price += text
        elif self._capture == "stock":
            self.stock += " " + text


def parse_product(html: str, url: str) -> dict:
    parser = ProductParser()
    parser.feed(html)
    match = re.search(r"[\d,]+\.\d{2}", parser.price)
    if not parser.title or not match:
        raise ValueError("Could not find a title and price on this page.")
    return {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "title": parser.title.strip(),
        "price_gbp": match.group(0).replace(",", ""),
        "in_stock": "in stock" in parser.stock.lower(),
        "url": url,
    }


def fetch(url: str, retries: int = 3, delay: float = 1.0) -> str:
    """GET with a polite user agent, retries and backoff."""
    request = urllib.request.Request(
        url, headers={"User-Agent": "price-monitor-demo/1.0 (personal project)"}
    )
    last_error = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                return response.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError) as error:
            last_error = error
            if attempt < retries - 1:
                time.sleep(delay * (2 ** attempt))
    raise RuntimeError(f"Failed after {retries} attempts: {last_error}")


def append_history(path: Path, row: dict) -> dict | None:
    """Append one check; return the previous row for the same URL, if any."""
    previous = None
    if path.exists():
        with path.open(newline="", encoding="utf-8") as handle:
            for old in csv.DictReader(handle):
                if old["url"] == row["url"]:
                    previous = old
    new_file = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow(row)
    return previous


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--url", default=DEFAULT_URL, help="product page to check")
    ap.add_argument("--out", default="price_history.csv", help="CSV history file")
    args = ap.parse_args()

    row = parse_product(fetch(args.url), args.url)
    previous = append_history(Path(args.out), row)

    print(f"{row['title']}: GBP {row['price_gbp']} "
          f"({'in stock' if row['in_stock'] else 'out of stock'})")
    if previous is None:
        print("First check recorded.")
    elif previous["price_gbp"] != row["price_gbp"]:
        print(f"PRICE CHANGED: {previous['price_gbp']} -> {row['price_gbp']}")
    else:
        print("No price change since last check.")
    print(f"History: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
