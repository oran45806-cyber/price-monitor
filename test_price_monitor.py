import tempfile
import unittest
from pathlib import Path

from price_monitor import append_history, parse_product

HTML = """
<html><body>
<h1>A Light in the Attic</h1>
<p class="price_color">£51.77</p>
<p class="instock availability">In stock</p>
</body></html>
"""


class ParseTest(unittest.TestCase):
    def test_parses_title_price_stock(self):
        row = parse_product(HTML, "https://example.com/book")
        self.assertEqual(row["title"], "A Light in the Attic")
        self.assertEqual(row["price_gbp"], "51.77")
        self.assertTrue(row["in_stock"])

    def test_history_returns_previous_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.csv"
            row = parse_product(HTML, "https://example.com/book")
            self.assertIsNone(append_history(path, row))
            self.assertEqual(append_history(path, row)["price_gbp"], "51.77")


if __name__ == "__main__":
    unittest.main()
