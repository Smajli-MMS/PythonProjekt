import io
import unittest
from unittest.mock import patch

from alpha_vantage import AlphaVantageClient, QuoteError
from main import evaluate


class StockTests(unittest.TestCase):
    def setUp(self):
        self.client = AlphaVantageClient("test")
        request = patch("alpha_vantage.urlopen")
        self.addCleanup(request.stop)
        self.request = request.start()

    def quote(self, text):
        self.request.return_value = io.BytesIO(
            b'{"Global Quote":{"01. symbol":"NVDA","05. price":"123.6200"}}'
        )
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

    def test_invalid_input_skips_request(self):
        for text in ("", "0xNVDA@10", "1xNVDA@0", "10x@3"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                evaluate(text, self.client)
        self.request.assert_not_called()

    def test_unavailable_quote(self):
        for body in (b'{"Global Quote":{}}', b'{"Information":"quota"}', b'bad json'):
            self.request.return_value = io.BytesIO(body)
            with self.subTest(body=body), self.assertRaises(QuoteError):
                evaluate("NVDA", self.client)
