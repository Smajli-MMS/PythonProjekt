import json
from decimal import Decimal, InvalidOperation
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import urlopen


class QuoteError(Exception):
    """Der Anbieter konnte keinen verwendbaren Kurs liefern."""


class AlphaVantageClient:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_current_price(self, ticker: str) -> Decimal:
        query = urlencode({"function": "GLOBAL_QUOTE", "symbol": ticker, "apikey": self.api_key})
        try:
            with urlopen(f"https://www.alphavantage.co/query?{query}", timeout=10) as response:
                data = json.load(response)
        except (OSError, HTTPException, ValueError) as error:
            raise QuoteError("Die Kursabfrage ist fehlgeschlagen. Bitte später erneut versuchen.") from error

        if isinstance(data, dict) and ("Note" in data or "Information" in data):
            raise QuoteError("Alpha Vantage hat die Abfrage eingeschränkt. Bitte API-Schlüssel und Abruflimit prüfen.")
        try:
            quote = data["Global Quote"]
            if quote["01. symbol"].upper() != ticker:
                raise ValueError
            price = Decimal(quote["05. price"])
            if not price.is_finite() or price <= 0:
                raise ValueError
        except (KeyError, TypeError, AttributeError, ValueError, InvalidOperation) as error:
            raise QuoteError(f"Kein gültiger Kurs für {ticker}. Bitte Ticker und API-Schlüssel prüfen.") from error
        return price
