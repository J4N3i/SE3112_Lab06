"""
Requirement E — Checkout Validation & Payment
Fake payment gateway and fake inventory injected via DI.
"""
import unittest
from unittest.mock import MagicMock
from src.cart import LineItem
from src.inventory import InventoryGateway
from src.checkout import CheckoutService, PaymentGateway, PaymentError
from src.discount import DiscountEngine


def make_inventory(**stock):
    inv = MagicMock(spec=InventoryGateway)
    inv.get_available.side_effect = lambda sku: stock.get(sku, 0)
    return inv


def make_payment(success=True):
    gw = MagicMock(spec=PaymentGateway)
    gw.charge.return_value = success
    return gw


def make_repo():
    repo = MagicMock()
    repo.saved = []
    repo.save.side_effect = lambda order: repo.saved.append(order)
    return repo


def cart_items(**skus_qty_price):
    return {sku: LineItem(sku, price, qty) for sku, (qty, price) in skus_qty_price.items()}


class TestCheckoutSuccess(unittest.TestCase):

    def setUp(self):
        self.inv = make_inventory(**{"SKU-W": 20})
        self.gw = make_payment(success=True)
        self.repo = make_repo()
        self.service = CheckoutService(self.inv, self.gw, self.repo)

    def test_successful_checkout_returns_order(self):
        items = cart_items(W=(2, 10.0))
        order = self.service.checkout({"SKU-W": LineItem("SKU-W", 10.0, 2)}, "tok_ok")
        self.assertIsNotNone(order)

    def test_successful_checkout_charges_correct_amount(self):
        items = {"SKU-W": LineItem("SKU-W", 10.0, 3)}  # total = 30
        self.service.checkout(items, "tok_ok")
        self.gw.charge.assert_called_once_with(30.0, "tok_ok")

    def test_empty_cart_raises(self):
        with self.assertRaises(ValueError):
            self.service.checkout({}, "tok_ok")


class TestCheckoutInventoryValidation(unittest.TestCase):

    def test_insufficient_inventory_at_checkout_raises(self):
        inv = make_inventory(**{"SKU-W": 1})
        gw = make_payment(success=True)
        repo = make_repo()
        service = CheckoutService(inv, gw, repo)
        items = {"SKU-W": LineItem("SKU-W", 10.0, 5)}  # need 5, only 1 available
        with self.assertRaises(ValueError) as ctx:
            service.checkout(items, "tok")
        self.assertIn("Inventory check failed", str(ctx.exception))

    def test_payment_not_called_when_inventory_fails(self):
        inv = make_inventory(**{"SKU-W": 0})
        gw = make_payment(success=True)
        repo = make_repo()
        service = CheckoutService(inv, gw, repo)
        items = {"SKU-W": LineItem("SKU-W", 10.0, 1)}
        with self.assertRaises(ValueError):
            service.checkout(items, "tok")
        gw.charge.assert_not_called()


class TestCheckoutPaymentFailure(unittest.TestCase):

    def test_payment_failure_raises_payment_error(self):
        inv = make_inventory(**{"SKU-W": 10})
        gw = make_payment(success=False)
        repo = make_repo()
        service = CheckoutService(inv, gw, repo)
        items = {"SKU-W": LineItem("SKU-W", 10.0, 1)}
        with self.assertRaises(PaymentError):
            service.checkout(items, "bad_tok")

    def test_order_not_saved_on_payment_failure(self):
        inv = make_inventory(**{"SKU-W": 10})
        gw = make_payment(success=False)
        repo = make_repo()
        service = CheckoutService(inv, gw, repo)
        items = {"SKU-W": LineItem("SKU-W", 10.0, 1)}
        with self.assertRaises(PaymentError):
            service.checkout(items, "bad_tok")
        repo.save.assert_not_called()


if __name__ == "__main__":
    unittest.main()
