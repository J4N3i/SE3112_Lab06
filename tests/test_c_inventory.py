"""
Requirement C — Inventory Reservation
Low inventory is simulated via a stub/mock of InventoryGateway.
"""
import unittest
from unittest.mock import MagicMock
from src.product import Product
from src.inventory import InventoryAwareCart, InventoryGateway


def make_catalog(*products):
    catalog = MagicMock()
    lookup = {p.sku: p for p in products}
    catalog.find_by_sku.side_effect = lambda sku: lookup.get(sku)
    return catalog


def make_inventory(**stock):
    """stub: make_inventory(SKU_W=5) → getAvailable('SKU_W') == 5"""
    inv = MagicMock(spec=InventoryGateway)
    inv.get_available.side_effect = lambda sku: stock.get(sku, 0)
    return inv


class TestInventoryReservation(unittest.TestCase):

    def setUp(self):
        self.widget = Product("SKU-W", "Widget", 10.0)
        self.catalog = make_catalog(self.widget)

    def test_add_within_stock_succeeds(self):
        inv = make_inventory(**{"SKU-W": 10})
        cart = InventoryAwareCart(self.catalog, inv)
        cart.add_item("SKU-W", 5)
        self.assertEqual(cart.items()["SKU-W"].quantity, 5)

    def test_add_exact_stock_succeeds(self):
        inv = make_inventory(**{"SKU-W": 3})
        cart = InventoryAwareCart(self.catalog, inv)
        cart.add_item("SKU-W", 3)
        self.assertEqual(cart.items()["SKU-W"].quantity, 3)

    def test_add_exceeds_stock_raises(self):
        inv = make_inventory(**{"SKU-W": 2})
        cart = InventoryAwareCart(self.catalog, inv)
        with self.assertRaises(ValueError) as ctx:
            cart.add_item("SKU-W", 5)
        self.assertIn("Insufficient inventory", str(ctx.exception))

    def test_zero_stock_raises(self):
        inv = make_inventory(**{"SKU-W": 0})
        cart = InventoryAwareCart(self.catalog, inv)
        with self.assertRaises(ValueError):
            cart.add_item("SKU-W", 1)

    def test_cumulative_quantity_checked_against_stock(self):
        """Adding 3 + 3 when only 5 available should fail on second add."""
        inv = make_inventory(**{"SKU-W": 5})
        cart = InventoryAwareCart(self.catalog, inv)
        cart.add_item("SKU-W", 3)
        with self.assertRaises(ValueError):
            cart.add_item("SKU-W", 3)

    def test_inventory_gateway_is_called_with_correct_sku(self):
        inv = make_inventory(**{"SKU-W": 10})
        cart = InventoryAwareCart(self.catalog, inv)
        cart.add_item("SKU-W", 1)
        inv.get_available.assert_called_with("SKU-W")


if __name__ == "__main__":
    unittest.main()
