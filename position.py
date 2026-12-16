from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Position:
    ticker: str
    quantity: int
    purchase_price: Decimal

    def earnings(self, current_price: Decimal) -> tuple[Decimal, Decimal]:
        invested = self.quantity * self.purchase_price
        profit = self.quantity * current_price - invested
        return profit, profit / invested * 100
