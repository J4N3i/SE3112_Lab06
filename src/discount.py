from abc import ABC, abstractmethod
from src.cart import LineItem


class DiscountRule(ABC):
    """Strategy interface for a single discount rule."""

    @abstractmethod
    def apply(self, items: dict[str, LineItem]) -> float:
        """Return the discount amount (positive number = money off)."""
        ...


class BulkDiscount(DiscountRule):
    """10% off a line when quantity >= 10."""

    THRESHOLD = 10
    RATE = 0.10

    def apply(self, items: dict[str, LineItem]) -> float:
        discount = 0.0
        for item in items.values():
            if item.quantity >= self.THRESHOLD:
                discount += item.subtotal() * self.RATE
        return discount


class OrderDiscount(DiscountRule):
    """5% off the whole order subtotal when subtotal >= 1000."""

    THRESHOLD = 1000
    RATE = 0.05

    def apply(self, items: dict[str, LineItem]) -> float:
        subtotal = sum(i.subtotal() for i in items.values())
        if subtotal >= self.THRESHOLD:
            return subtotal * self.RATE
        return 0.0


class DiscountEngine:
    """Applies a pluggable list of rules and returns the final total."""

    def __init__(self, rules: list[DiscountRule] = None):
        self._rules = rules or []

    def add_rule(self, rule: DiscountRule) -> None:
        self._rules.append(rule)

    def apply(self, items: dict[str, LineItem]) -> float:
        """Return total after all discounts (discounts do not stack on each other)."""
        subtotal = sum(i.subtotal() for i in items.values())
        total_discount = sum(rule.apply(items) for rule in self._rules)
        return max(0.0, subtotal - total_discount)
