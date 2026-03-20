"""
Requirement A — Product Model & Catalog
TDD cycle: RED tests written first, then GREEN implementation, then REFACTOR.
"""
import unittest
from src.product import Product, Catalog


class TestProduct(unittest.TestCase):

    # ── RED: these tests were written BEFORE any implementation ──────────────

    def test_create_product_stores_fields(self):
        p = Product(sku="SKU-001", name="Widget", price=9.99)
        self.assertEqual(p.sku, "SKU-001")
        self.assertEqual(p.name, "Widget")
        self.assertAlmostEqual(p.price, 9.99)

    def test_price_zero_is_allowed(self):
        p = Product(sku="FREE-01", name="Freebie", price=0)
        self.assertEqual(p.price, 0)

    def test_negative_price_raises(self):
        with self.assertRaises(ValueError):
            Product(sku="BAD-01", name="Bad", price=-1)

    def test_empty_sku_raises(self):
        with self.assertRaises(ValueError):
            Product(sku="", name="No SKU", price=5.0)

    def test_empty_name_raises(self):
        with self.assertRaises(ValueError):
            Product(sku="SKU-002", name="", price=5.0)


class TestCatalog(unittest.TestCase):

    def setUp(self):
        self.catalog = Catalog()
        self.p1 = Product("SKU-A", "Alpha", 10.0)
        self.p2 = Product("SKU-B", "Beta", 20.0)

    def test_add_and_find_product(self):
        self.catalog.add_product(self.p1)
        result = self.catalog.find_by_sku("SKU-A")
        self.assertEqual(result, self.p1)

    def test_find_missing_sku_returns_none(self):
        result = self.catalog.find_by_sku("MISSING")
        self.assertIsNone(result)

    def test_multiple_products(self):
        self.catalog.add_product(self.p1)
        self.catalog.add_product(self.p2)
        self.assertEqual(self.catalog.find_by_sku("SKU-A"), self.p1)
        self.assertEqual(self.catalog.find_by_sku("SKU-B"), self.p2)

    def test_adding_same_sku_overwrites(self):
        self.catalog.add_product(self.p1)
        updated = Product("SKU-A", "Alpha v2", 12.0)
        self.catalog.add_product(updated)
        self.assertEqual(self.catalog.find_by_sku("SKU-A").name, "Alpha v2")


if __name__ == "__main__":
    unittest.main()
