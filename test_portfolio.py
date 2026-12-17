import io
import json
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from alpha_vantage import QuoteError
from main import main


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "positions.json"
        client = patch("main.AlphaVantageClient")
        self.addCleanup(client.stop)
        self.quote = client.start().return_value.get_current_price

    def session(self, *commands):
        output = io.StringIO()
        with (
            patch.dict("os.environ", {"ALPHA_VANTAGE_API_KEY": "test"}),
            patch("main.PORTFOLIO_PATH", self.path),
            patch("builtins.input", side_effect=[*commands, "q"]),
            patch("sys.stdout", output),
            patch("sys.stderr", output),
        ):
            self.assertEqual(main(), 0)
        return output.getvalue()

    def test_restart_and_weighted_return(self):
        self.session("2", "3 x NVDA @ 100,00$ 2020-01-01", "Add 1xNVDA@200")
        self.quote.assert_not_called()
        self.quote.return_value = Decimal("150")
        output = self.session("3")
        self.quote.assert_called_once_with("NVDA")
        self.assertIn("2020-01-01", output)
        self.assertIn("+150.00 USD (+50.00 %)", output)
        self.assertIn("-50.00 USD (-25.00 %)", output)
        self.assertIn("Gesamt: +100.00 USD (+20.00 %)", output)

    def test_automatic_price_and_date(self):
        self.quote.return_value = Decimal("0.0042")
        self.session("Add 3xNVDA")
        self.assertEqual(json.loads(self.path.read_text()), [
            {"ticker": "NVDA", "quantity": 3, "purchase_price": "0.0042",
             "date": date.today().isoformat()}
        ])

    def test_failed_quote_does_not_save_or_show_partial_total(self):
        self.quote.side_effect = [QuoteError("offline"), Decimal("100"), QuoteError("offline")]
        output = self.session("Add 1xTSLA", "Add 1xNVDA@80", "Add 2xAAPL@90", "3")
        self.assertEqual(len(json.loads(self.path.read_text())), 2)
        self.assertIn("+20.00 USD", output)
        self.assertIn("Kurs fehlt", output)
        self.assertNotIn("Gesamt:", output)

    def test_invalid_purchases_and_empty_portfolio(self):
        output = self.session("Add 0xNVDA", "Add 3xNVDA 2020-01-01", "Add 1xNVDA@0", "3")
        self.assertIn("Portfolio ist leer", output)
        self.assertFalse(self.path.exists())
        self.quote.assert_not_called()

    def test_broken_file_is_preserved(self):
        self.path.write_text("[{")
        self.assertIn("ungültige Daten", self.session("Add 1xNVDA@20"))
        self.assertEqual(self.path.read_text(), "[{")
