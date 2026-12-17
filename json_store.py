import json
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from portfolio import Purchase
from position import Position
from stock_input import TICKER


def decode_purchase(row: dict) -> Purchase:
    ticker = row["ticker"]
    quantity = row["quantity"]
    price = Decimal(str(row["purchase_price"]))
    purchased = date.fromisoformat(row["date"])
    if not re.fullmatch(TICKER, ticker) or type(quantity) is not int or quantity <= 0:
        raise ValueError
    if not price.is_finite() or price <= 0:
        raise ValueError
    return Purchase(Position(ticker, quantity, price), purchased)


class JsonPurchaseStore:
    def __init__(self, path: Path):
        self.path = path

    def load(self) -> list[Purchase]:
        try:
            rows = json.loads(self.path.read_text(encoding="utf-8"), parse_float=Decimal)
            if not isinstance(rows, list):
                raise ValueError
            return [decode_purchase(row) for row in rows]
        except FileNotFoundError:
            return []
        except (ValueError, KeyError, TypeError, InvalidOperation) as error:
            raise ValueError(f"{self.path.name} enthält ungültige Daten. Bitte Datei prüfen.") from error

    def add(self, purchase: Purchase) -> None:
        # Exklusiv öffnen, damit zwei Programmfenster keine Käufe überschreiben.
        temporary = self.path.with_suffix(".json.tmp")
        try:
            file = temporary.open("x", encoding="utf-8")
        except FileExistsError as error:
            raise OSError(f"{temporary.name} existiert bereits. Bitte laufenden Schreibvorgang prüfen.") from error

        try:
            with file:
                purchases = self.load()
                purchases.append(purchase)
                rows = [
                    {
                        "ticker": item.position.ticker,
                        "quantity": item.position.quantity,
                        "purchase_price": str(item.position.purchase_price),
                        "date": item.purchased.isoformat(),
                    }
                    for item in purchases
                ]
                json.dump(rows, file, indent=2)
                file.write("\n")
            temporary.replace(self.path)
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
