from abc import ABC, abstractmethod
from datetime import datetime
from src.cart import LineItem
from src.discount import DiscountEngine
from src.inventory import InventoryGateway


# ── Order & Repository ────────────────────────────────────────────────────────

class Order:
    """Immutable order record created after successful checkout."""

    def __init__(self, order_id: str, items: dict[str, LineItem],
                 total: float, timestamp: datetime = None):
        self.order_id = order_id
        self.items = dict(items)
        self.total = total
        self.timestamp = timestamp or datetime.utcnow()

    def __repr__(self):
        return f"Order(id={self.order_id!r}, total={self.total}, items={len(self.items)})"


class OrderRepository(ABC):
    """Persistence interface — swap real DB / fake in tests."""

    @abstractmethod
    def save(self, order: Order) -> None: ...

    @abstractmethod
    def find_by_id(self, order_id: str): ...


# ── Payment Gateway ───────────────────────────────────────────────────────────

class PaymentGateway(ABC):
    """Interface for charging a payment token."""

    @abstractmethod
    def charge(self, amount: float, token: str) -> bool:
        """Return True on success, raise or return False on failure."""
        ...


class PaymentError(Exception):
    pass


# ── Checkout Service ──────────────────────────────────────────────────────────

import uuid


class CheckoutService:
    """Orchestrates: inventory check → discount → charge → persist."""

    def __init__(self,
                 inventory: InventoryGateway,
                 payment: PaymentGateway,
                 repository: OrderRepository,
                 discount_engine: DiscountEngine = None):
        self._inventory = inventory
        self._payment = payment
        self._repo = repository
        self._discount_engine = discount_engine or DiscountEngine()

    def checkout(self, cart_items: dict[str, LineItem], payment_token: str) -> Order:
        if not cart_items:
            raise ValueError("Cart is empty")

        # 1. Validate inventory is still available
        for sku, item in cart_items.items():
            available = self._inventory.get_available(sku)
            if item.quantity > available:
                raise ValueError(
                    f"Inventory check failed for '{sku}': "
                    f"need {item.quantity}, available {available}"
                )

        # 2. Compute final total with discounts
        final_total = self._discount_engine.apply(cart_items)

        # 3. Charge payment gateway
        success = self._payment.charge(final_total, payment_token)
        if not success:
            raise PaymentError(f"Payment declined for token '{payment_token}'")

        # 4. Persist and return Order
        order = Order(
            order_id=str(uuid.uuid4()),
            items=cart_items,
            total=final_total,
        )
        self._repo.save(order)
        return order
