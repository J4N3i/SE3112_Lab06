"""
Requirement F — Order History & Simple Persistence
Uses an in-memory fake repository to test save and retrieval.
"""
import unittest
from datetime import datetime
from src.cart import LineItem
from src.checkout import CheckoutService, Order, OrderRepository, PaymentGateway
from src.inventory import InventoryGateway
from unittest.mock import MagicMock


# ── Fake implementations (in-memory doubles) ─────────────────────────────────

class FakeOrderRepository(OrderRepository):
    """In-memory repo — no DB required."""

    def __init__(self):
        self._store: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def find_by_id(self, order_id: str):
        return self._store.get(order_id)

    def all(self):
        return list(self._store.values())


class FakePaymentGateway(PaymentGateway):
    def __init__(self, success=True):
        self._success = success
        self.charged_amounts = []

    def charge(self, amount: float, token: str) -> bool:
        self.charged_amounts.append(amount)
        return self._success


class FakeInventory(InventoryGateway):
    def __init__(self, **stock):
        self._stock = stock

    def get_available(self, sku: str) -> int:
        return self._stock.get(sku, 999)


# ── Tests ─────────────────────────────────────────────────────────────────────

class TestOrderPersistence(unittest.TestCase):

    def _make_service(self, payment_success=True):
        self.repo = FakeOrderRepository()
        inv = FakeInventory(**{"SKU-W": 100})
        gw = FakePaymentGateway(success=payment_success)
        return CheckoutService(inv, gw, self.repo)

    def test_successful_checkout_saves_order(self):
        service = self._make_service()
        items = {"SKU-W": LineItem("SKU-W", 10.0, 2)}
        order = service.checkout(items, "tok_ok")
        self.assertEqual(len(self.repo.all()), 1)

    def test_saved_order_has_correct_total(self):
        service = self._make_service()
        items = {"SKU-W": LineItem("SKU-W", 15.0, 4)}  # total = 60
        order = service.checkout(items, "tok_ok")
        saved = self.repo.find_by_id(order.order_id)
        self.assertAlmostEqual(saved.total, 60.0)

    def test_saved_order_has_line_items(self):
        service = self._make_service()
        items = {"SKU-W": LineItem("SKU-W", 10.0, 3)}
        order = service.checkout(items, "tok_ok")
        saved = self.repo.find_by_id(order.order_id)
        self.assertIn("SKU-W", saved.items)

    def test_saved_order_has_timestamp(self):
        service = self._make_service()
        items = {"SKU-W": LineItem("SKU-W", 10.0, 1)}
        order = service.checkout(items, "tok_ok")
        saved = self.repo.find_by_id(order.order_id)
        self.assertIsInstance(saved.timestamp, datetime)

    def test_failed_payment_does_not_persist_order(self):
        service = self._make_service(payment_success=False)
        items = {"SKU-W": LineItem("SKU-W", 10.0, 1)}
        try:
            service.checkout(items, "bad_tok")
        except Exception:
            pass
        self.assertEqual(len(self.repo.all()), 0)

    def test_multiple_orders_stored_independently(self):
        service = self._make_service()
        items1 = {"SKU-W": LineItem("SKU-W", 10.0, 1)}
        items2 = {"SKU-W": LineItem("SKU-W", 10.0, 2)}
        o1 = service.checkout(items1, "tok1")
        o2 = service.checkout(items2, "tok2")
        self.assertNotEqual(o1.order_id, o2.order_id)
        self.assertEqual(len(self.repo.all()), 2)


if __name__ == "__main__":
    unittest.main()
