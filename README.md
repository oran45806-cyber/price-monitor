# Price Monitor (personal project)

A small Python tool that checks a public product page, records the price and
stock status to a CSV history file, and flags it when the price changes.

Built as a portfolio piece for web-scraping / automation work. The demo target
is [books.toscrape.com](https://books.toscrape.com), a site made for scraping
practice — no login, no private data.

## Run it

```bash
python price_monitor.py
python price_monitor.py --url <product-page-url> --out price_history.csv
```

Output:

```text
A Light in the Attic: GBP 51.77 (in stock)
First check recorded.
History: price_history.csv
```

Run it again later and it compares against the last check:

```text
PRICE CHANGED: 51.77 -> 49.99
```

## What's inside

- Standard library only — nothing to install (Python 3.10+)
- Retries with backoff, polite user agent, request timeout
- CSV history: timestamp, title, price, stock, URL
- Unit tests: `python -m unittest`

## Schedule it

Windows Task Scheduler or cron, e.g. every morning:

```cron
0 9 * * * cd /path/to/price-monitor && python3 price_monitor.py
```
