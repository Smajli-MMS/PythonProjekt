from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol

from position import Position


class PriceProvider(Protocol):
    def get_current_price(self, ticker: str) -> Decimal: ...


@dataclass(frozen=True)
class Purchase:
    position: Position
    purchased: date


class PurchaseStore(Protocol):
    def add(self, purchase: Purchase) -> None: ...
    def load(self) -> list[Purchase]: ...


def add_purchase(store: PurchaseStore, provider: PriceProvider, ticker: str,
                 quantity: int, price: Decimal | None, purchased: date) -> Purchase:
    if price is None:
        price = provider.get_current_price(ticker)
    purchase = Purchase(Position(ticker, quantity, price), purchased)
    store.add(purchase)
    return purchase


def totals(purchases: list[Purchase], prices: dict[str, Decimal]) -> tuple[Decimal, Decimal]:
    invested = Decimal(0)
    profit = Decimal(0)
    for purchase in purchases:
        position = purchase.position
        invested += position.quantity * position.purchase_price
        profit += position.earnings(prices[position.ticker])[0]
    return profit, profit / invested * 100
