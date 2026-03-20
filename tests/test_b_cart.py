"""
Requirement B — Shopping Cart: Add / Remove / Total
Catalog is mocked so cart tests stay focused on cart behaviour only.
"""
import unittest
from unittest.mock import MagicMock
from src.product import Product
from src.cart import Cart, LineItem


def make_catalog(*products):
    """Helper: build a MagicMock catalog that knows a set of products."""
    catalog = MagicMock()
    lookup = {p.sku: p for p in products}
    catalog.find_by_sku.side_effect = lambda sku: lookup.get(sku)
    return catalog


class TestCart(unittest.TestCase):

    def setUp(self):
        self.widget = Product("SKU-W", "Widget", 10.0)
        self.gadget = Product("SKU-G", "Gadget", 25.0)
        self.catalog = make_catalog(self.widget, self.gadget)
        self.cart = Cart(self.catalog)

    # ── add_item ─────────────────────────────────────────────────────────────

    def test_add_item_increases_item_count(self):
        self.cart.add_item("SKU-W", 2)
        self.assertIn("SKU-W", self.cart.items())

    def test_add_unknown_sku_raises(self):
        with self.assertRaises(ValueError):
            self.cart.add_item("UNKNOWN", 1)

    def test_add_zero_quantity_raises(self):
        with self.assertRaises(ValueError):
            self.cart.add_item("SKU-W", 0)

    def test_add_negative_quantity_raises(self):
        with self.assertRaises(ValueError):
            self.cart.add_item("SKU-W", -3)

    def test_add_same_sku_twice_accumulates_quantity(self):
        self.cart.add_item("SKU-W", 2)
        self.cart.add_item("SKU-W", 3)
        self.assertEqual(self.cart.items()["SKU-W"].quantity, 5)

    # ── remove_item ───────────────────────────────────────────────────────────

    def test_remove_item(self):
        self.cart.add_item("SKU-W", 1)
        self.cart.remove_item("SKU-W")
        self.assertNotIn("SKU-W", self.cart.items())

    def test_remove_missing_item_raises(self):
        with self.assertRaises(ValueError):
            self.cart.remove_item("SKU-W")

    # ── total ─────────────────────────────────────────────────────────────────

    def test_empty_cart_total_is_zero(self):
        self.assertAlmostEqual(self.cart.total(), 0.0)

    def test_total_single_item(self):
        self.cart.add_item("SKU-W", 3)
        self.assertAlmostEqual(self.cart.total(), 30.0)  # 3 × 10

    def test_total_multiple_items(self):
        self.cart.add_item("SKU-W", 2)   # 20
        self.cart.add_item("SKU-G", 1)   # 25
        self.assertAlmostEqual(self.cart.total(), 45.0)


if __name__ == "__main__":
    unittest.main()
