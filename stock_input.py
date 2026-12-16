import re
from decimal import Decimal

from position import Position


TICKER = r"[A-Z][A-Z0-9]*(?:[.-][A-Z0-9]+)*"


def parse_input(text: str) -> str | Position:
    text = text.strip().upper()
    if re.fullmatch(TICKER, text):
        return text

    match = re.fullmatch(rf"([0-9]+)X({TICKER})@([0-9]+(?:[.,][0-9]+)?)\$?", text)
    if not match:
        raise ValueError("Erwartet wird ein Ticker oder eine Position wie 10xNVDA@80.2.")

    quantity, ticker, price = match.groups()
    position = Position(ticker, int(quantity), Decimal(price.replace(",", ".")))
    if position.quantity <= 0 or position.purchase_price <= 0:
        raise ValueError("Stückzahl und Kaufpreis müssen größer als null sein.")
    return position
