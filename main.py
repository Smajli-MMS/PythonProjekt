import os
import sys
from decimal import Decimal
from typing import Protocol

from alpha_vantage import AlphaVantageClient, QuoteError
from stock_input import parse_input


QUIT_COMMANDS = {"Q", "QUIT", "EXIT"}


class PriceProvider(Protocol):
    def get_current_price(self, ticker: str) -> Decimal: ...


def format_usd(amount: Decimal) -> str:
    """Beträge unter 1 USD (Pennystocks) mit vier statt zwei Nachkommastellen."""
    decimals = 4 if abs(amount) < 1 else 2
    return f"{amount:.{decimals}f} USD"


def evaluate(text: str, provider: PriceProvider) -> str:
    entry = parse_input(text)
    if isinstance(entry, str):
        price = provider.get_current_price(entry)
        return f"{entry}: {format_usd(price)}"

    price = provider.get_current_price(entry.ticker)
    profit, percent = entry.earnings(price)
    return f"{entry.ticker}: {format_usd(price)} | Total: {profit:+.2f} USD ({percent:+.2f} %)"


def main() -> int:
    key = os.environ.get("ALPHA_VANTAGE_API_KEY", "").strip()
    if not key:
        print("Bitte ALPHA_VANTAGE_API_KEY als Umgebungsvariable setzen.", file=sys.stderr)
        return 1

    client = AlphaVantageClient(key)
    print("Beenden mit q.")
    while True:
        try:
            text = input("USD-Aktie oder Position (z. B. NVDA oder 10xNVDA@80.2): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not text:
            continue
        if text.upper() in QUIT_COMMANDS:
            return 0
        try:
            print(evaluate(text, client))
        except (ValueError, QuoteError) as error:
            print(f"Eingabefehler oder Kurs nicht verfügbar: {error}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
