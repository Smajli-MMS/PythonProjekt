import re
from datetime import date
from decimal import Decimal

from position import Position


# US-Kürzel: 1 bis 5 Buchstaben, optional eine Aktienklasse wie BRK.B oder BF-B.
# Börsensuffixe wie MBG.DEX oder VOD.LON werden abgelehnt, weil Alpha Vantage
# diese Kurse in der Landeswährung liefert und nicht in USD.
TICKER = r"[A-Z]{1,5}(?:[.-][A-Z])?"
FOREIGN_TICKER = r"[A-Z0-9]+[.-][A-Z0-9]{2,}"


def parse_input(text: str) -> str | Position:
    text = text.strip().upper()
    # Leerzeichen rund um "x" und "@" erlauben, z. B. "10 x NVDA @ 80.2".
    text = re.sub(r"\s*([X@])\s*", r"\1", text)

    if re.fullmatch(TICKER, text):
        return text

    match = re.fullmatch(rf"([0-9]+)X({TICKER})@([0-9]+(?:[.,][0-9]+)?)\$?", text)
    if not match:
        if re.fullmatch(rf"(?:[0-9]+X)?{FOREIGN_TICKER}(?:@.*)?", text):
            raise ValueError("Nur US-Aktien in USD werden unterstützt (z. B. NVDA oder BRK.B).")
        raise ValueError("Erwartet wird ein Ticker oder eine Position wie 10xNVDA@80.2.")

    quantity, ticker, price = match.groups()
    position = Position(ticker, int(quantity), Decimal(price.replace(",", ".")))
    if position.quantity <= 0 or position.purchase_price <= 0:
        raise ValueError("Stückzahl und Kaufpreis müssen größer als null sein.")
    return position


def parse_purchase(text: str) -> tuple[str, int, Decimal | None, date]:
    """Kauf mit optionalem Preis und optionalem Datum im Format JJJJ-MM-TT."""
    text = re.sub(r"^add\s+", "", text.strip(), flags=re.IGNORECASE)
    match = re.fullmatch(
        rf"([0-9]+)\s*X\s*({TICKER})(?:\s*@\s*([0-9]+(?:[.,][0-9]+)?)\$?)?"
        r"(?:\s+([0-9]{4}-[0-9]{2}-[0-9]{2}))?",
        text.upper(),
    )
    if not match:
        raise ValueError("Kauf wie 3xNVDA oder 3xNVDA@111.2$ 2026-12-01 eingeben.")
    count, ticker, price, day = match.groups()
    quantity = int(count)
    amount = Decimal(price.replace(",", ".")) if price else None
    if quantity <= 0 or (amount is not None and amount <= 0):
        raise ValueError("Stückzahl und Kaufpreis müssen größer als null sein.")
    today = date.today()
    purchased = date.fromisoformat(day) if day else today
    if purchased > today:
        raise ValueError("Das Kaufdatum liegt in der Zukunft.")
    if purchased != today and amount is None:
        raise ValueError("Für frühere Käufe bitte den damaligen Kaufpreis angeben.")
    return ticker, quantity, amount, purchased
