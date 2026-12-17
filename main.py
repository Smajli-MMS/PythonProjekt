import os
import sys
from decimal import Decimal
from pathlib import Path

from alpha_vantage import AlphaVantageClient, QuoteError
from json_store import JsonPurchaseStore
from portfolio import PriceProvider, PurchaseStore, add_purchase, totals
from stock_input import parse_input, parse_purchase


QUIT_COMMANDS = {"Q", "QUIT", "EXIT"}


PORTFOLIO_PATH = Path(__file__).with_name("positions.json")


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


def show_portfolio(store: PurchaseStore, provider: PriceProvider) -> None:
    purchases = store.load()
    if not purchases:
        print("Dein Portfolio ist leer. Mit 2 kannst du einen Kauf speichern.")
        return

    prices = {}
    tickers = dict.fromkeys(item.position.ticker for item in purchases)
    for ticker in tickers:
        try:
            prices[ticker] = provider.get_current_price(ticker)
        except QuoteError as error:
            print(f"{ticker}: {error}", file=sys.stderr)

    for item in purchases:
        position = item.position
        purchase = (f"{item.purchased} | {position.quantity}x{position.ticker} "
                    f"@ {format_usd(position.purchase_price)}")
        price = prices.get(position.ticker)
        if price is None:
            print(f"{purchase} | Kurs fehlt")
            continue
        profit, percent = position.earnings(price)
        print(f"{purchase} | Kurs {format_usd(price)} | {profit:+.2f} USD ({percent:+.2f} %)")

    if len(prices) == len(tickers):
        profit, percent = totals(purchases, prices)
        print(f"Gesamt: {profit:+.2f} USD ({percent:+.2f} %)")
    else:
        print("Gesamtergebnis nicht verfügbar, da Kurse fehlen.")


def main() -> int:
    key = os.environ.get("ALPHA_VANTAGE_API_KEY", "").strip()
    if not key:
        print("Bitte ALPHA_VANTAGE_API_KEY als Umgebungsvariable setzen.", file=sys.stderr)
        return 1

    client = AlphaVantageClient(key)
    store = JsonPurchaseStore(PORTFOLIO_PATH)
    while True:
        try:
            print("\n1 Kurs oder Gewinn abfragen | 2 Position hinzufügen | 3 Portfolio | q Ende")
            text = input("Auswahl oder direkte Eingabe: ").strip()
            adding = text == "2" or text.lower().startswith("add ")
            if text == "3":
                show_portfolio(store, client)
                continue
            if text == "1":
                text = input("Aktie oder Position (NVDA oder 10xNVDA@80.2): ").strip()
            elif text == "2":
                text = input("Kauf (3xNVDA oder 3xNVDA@111.2$ [JJJJ-MM-TT]): ").strip()
            if text.upper() in QUIT_COMMANDS:
                return 0
            if not text:
                continue
            if adding:
                item = add_purchase(store, client, *parse_purchase(text))
                position = item.position
                print(f"Gespeichert: {position.quantity}x{position.ticker} "
                      f"@ {format_usd(position.purchase_price)} am {item.purchased}")
            else:
                print(evaluate(text, client))
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        except ValueError as error:
            print(f"Eingabefehler: {error}", file=sys.stderr)
        except (QuoteError, OSError) as error:
            print(error, file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
