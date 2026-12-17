import io
import unittest
from decimal import Decimal
from unittest.mock import patch

from alpha_vantage import AlphaVantageClient, QuoteError
from main import evaluate, format_usd, main
from position import Position
from stock_input import parse_input


class StockTests(unittest.TestCase):
    def setUp(self):
        self.client = AlphaVantageClient("test")
        request = patch("alpha_vantage.urlopen")
        self.addCleanup(request.stop)
        self.request = request.start()

    def quote(self, text, body=b'{"Global Quote":{"01. symbol":"NVDA","05. price":"123.6200"}}'):
        self.request.return_value = io.BytesIO(body)
        return evaluate(text, self.client)

    def test_ticker(self):
        self.assertEqual(self.quote("nvda"), "NVDA: 123.62 USD")
        self.assertIn("symbol=NVDA", self.request.call_args.args[0])

    def test_profit(self):
        self.assertIn("+434.20 USD (+54.14 %)", self.quote("10xNVDA@80.2"))

    def test_loss(self):
        self.assertIn("-152.76 USD (-38.19 %)", self.quote("2xNVDA@200"))

    def test_unchanged(self):
        self.assertIn("+0.00 USD (+0.00 %)", self.quote("1xNVDA@123,62$"))

    def test_penny_stock_shows_four_decimals(self):
        body = b'{"Global Quote":{"01. symbol":"ABC","05. price":"0.0042"}}'
        self.assertEqual(self.quote("ABC", body), "ABC: 0.0042 USD")

    def test_invalid_input_skips_request(self):
        for text in ("", "0xNVDA@10", "1xNVDA@0", "10x@3", "MBG.DEX", "10xVOD.LON@2"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                evaluate(text, self.client)
        self.request.assert_not_called()

    def test_unavailable_quote(self):
        for body in (b'{"Global Quote":{}}', b'{"Information":"quota"}', b'bad json'):
            self.request.return_value = io.BytesIO(body)
            with self.subTest(body=body), self.assertRaises(QuoteError):
                evaluate("NVDA", self.client)

    def test_other_symbol_in_answer(self):
        body = b'{"Global Quote":{"01. symbol":"AMD","05. price":"150.00"}}'
        with self.assertRaises(QuoteError):
            self.quote("NVDA", body)

    def test_network_error(self):
        self.request.side_effect = OSError("keine Verbindung")
        with self.assertRaises(QuoteError):
            evaluate("NVDA", self.client)


class InputTests(unittest.TestCase):
    def test_share_classes(self):
        self.assertEqual(parse_input("brk.b"), "BRK.B")
        self.assertEqual(parse_input("BF-B"), "BF-B")

    def test_foreign_exchange_message(self):
        with self.assertRaisesRegex(ValueError, "Nur US-Aktien"):
            parse_input("MBG.DEX")

    def test_spaces_in_position(self):
        self.assertEqual(
            parse_input(" 10 x NVDA @ 80,2 "),
            Position("NVDA", 10, Decimal("80.2")),
        )

    def test_format_usd(self):
        self.assertEqual(format_usd(Decimal("123.618")), "123.62 USD")
        self.assertEqual(format_usd(Decimal("0.5")), "0.5000 USD")


class MainLoopTests(unittest.TestCase):
    @patch.dict("os.environ", {"ALPHA_VANTAGE_API_KEY": "test"})
    @patch("main.AlphaVantageClient")
    def test_loop_continues_after_error_and_quits(self, client):
        client.return_value.get_current_price.return_value = Decimal("123.62")
        inputs = iter(["", "kein ticker!", "NVDA", "q"])
        with patch("builtins.input", lambda _: next(inputs)), \
                patch("sys.stdout", new_callable=io.StringIO) as out, \
                patch("sys.stderr", new_callable=io.StringIO) as err:
            self.assertEqual(main(), 0)
        self.assertIn("NVDA: 123.62 USD", out.getvalue())
        self.assertIn("Eingabefehler", err.getvalue())

    @patch.dict("os.environ", {"ALPHA_VANTAGE_API_KEY": ""})
    def test_missing_key(self):
        with patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(main(), 1)


if __name__ == "__main__":
    unittest.main()
