"""
Requirement D — Discount Rules
Each rule is unit-tested in isolation; DiscountEngine is tested for composition.
"""
import unittest
from src.cart import LineItem
from src.discount import BulkDiscount, OrderDiscount, DiscountEngine


def items(**skus_qty_price):
    """Helper: items(W=(5, 10.0)) → {'W': LineItem('W', 10.0, 5)}"""
    result = {}
    for sku, (qty, price) in skus_qty_price.items():
        result[sku] = LineItem(sku, price, qty)
    return result


class TestBulkDiscount(unittest.TestCase):

    def setUp(self):
        self.rule = BulkDiscount()

    def test_no_discount_below_threshold(self):
        cart = items(W=(9, 10.0))   # 9 < 10 → no discount
        self.assertAlmostEqual(self.rule.apply(cart), 0.0)

    def test_discount_at_threshold(self):
        cart = items(W=(10, 10.0))  # 10 × 10 × 10% = 10
        self.assertAlmostEqual(self.rule.apply(cart), 10.0)

    def test_discount_above_threshold(self):
        cart = items(W=(20, 5.0))   # 20 × 5 × 10% = 10
        self.assertAlmostEqual(self.rule.apply(cart), 10.0)

    def test_only_qualifying_lines_discounted(self):
        cart = items(W=(10, 10.0), G=(1, 50.0))  # only W qualifies
        self.assertAlmostEqual(self.rule.apply(cart), 10.0)


class TestOrderDiscount(unittest.TestCase):

    def setUp(self):
        self.rule = OrderDiscount()

    def test_no_discount_below_threshold(self):
        cart = items(W=(9, 100.0))  # 900 < 1000
        self.assertAlmostEqual(self.rule.apply(cart), 0.0)

    def test_discount_at_threshold(self):
        cart = items(W=(10, 100.0))  # 1000 × 5% = 50
        self.assertAlmostEqual(self.rule.apply(cart), 50.0)

    def test_discount_above_threshold(self):
        cart = items(W=(20, 100.0))  # 2000 × 5% = 100
        self.assertAlmostEqual(self.rule.apply(cart), 100.0)


class TestDiscountEngine(unittest.TestCase):

    def test_no_rules_returns_subtotal(self):
        engine = DiscountEngine()
        cart = items(W=(2, 10.0))
        self.assertAlmostEqual(engine.apply(cart), 20.0)

    def test_single_bulk_rule(self):
        engine = DiscountEngine(rules=[BulkDiscount()])
        cart = items(W=(10, 10.0))   # 100 subtotal − 10 discount = 90
        self.assertAlmostEqual(engine.apply(cart), 90.0)

    def test_single_order_rule(self):
        engine = DiscountEngine(rules=[OrderDiscount()])
        cart = items(W=(10, 100.0))  # 1000 subtotal − 50 = 950
        self.assertAlmostEqual(engine.apply(cart), 950.0)

    def test_both_rules_combined(self):
        """Bulk + order discounts both apply independently."""
        engine = DiscountEngine(rules=[BulkDiscount(), OrderDiscount()])
        # 10 × 200 = 2000 subtotal
        # bulk: 10 × 200 × 10% = 200
        # order: 2000 × 5% = 100
        # total discount = 300 → final = 1700
        cart = items(W=(10, 200.0))
        self.assertAlmostEqual(engine.apply(cart), 1700.0)

    def test_result_never_goes_negative(self):
        engine = DiscountEngine(rules=[BulkDiscount(), OrderDiscount()])
        cart = items(W=(10, 0.01))
        self.assertGreaterEqual(engine.apply(cart), 0.0)


if __name__ == "__main__":
    unittest.main()
