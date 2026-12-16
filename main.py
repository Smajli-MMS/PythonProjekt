import os
import sys
from decimal import Decimal
from typing import Protocol

from alpha_vantage import AlphaVantageClient, QuoteError
from stock_input import parse_input


class PriceProvider(Protocol):
    def get_current_price(self, ticker: str) -> Decimal: ...


def evaluate(text: str, provider: PriceProvider) -> str:
    entry = parse_input(text)
    if isinstance(entry, str):
        price = provider.get_current_price(entry)
        return f"{entry}: {price:.2f} USD"

    price = provider.get_current_price(entry.ticker)
    profit, percent = entry.earnings(price)
    return f"{entry.ticker}: {price:.2f} USD | Total: {profit:+.2f} USD ({percent:+.2f} %)"


def main() -> int:
    key = os.environ.get("ALPHA_VANTAGE_API_KEY", "").strip()
    if not key:
        print("Bitte ALPHA_VANTAGE_API_KEY als Umgebungsvariable setzen.", file=sys.stderr)
        return 1
    try:
        text = input("USD-Aktie oder Position (z. B. NVDA oder 10xNVDA@80.2): ")
        print(evaluate(text, AlphaVantageClient(key)))
    except (ValueError, QuoteError, EOFError) as error:
        print(f"Eingabefehler oder Kurs nicht verfügbar: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
