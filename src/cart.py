from src.product import Catalog


class LineItem:
    """Represents a single line in the cart (SKU + quantity)."""

    def __init__(self, sku: str, price: float, quantity: int):
        if quantity <= 0 or not isinstance(quantity, int):
            raise ValueError("Quantity must be a positive integer")
        self.sku = sku
        self.price = price
        self.quantity = quantity

    def subtotal(self) -> float:
        return self.price * self.quantity


class Cart:
    """Shopping cart backed by a Catalog for price lookups."""

    def __init__(self, catalog: Catalog):
        self._catalog = catalog
        self._items: dict[str, LineItem] = {}

    def add_item(self, sku: str, quantity: int) -> None:
        product = self._catalog.find_by_sku(sku)
        if product is None:
            raise ValueError(f"Product '{sku}' not found in catalog")
        if quantity <= 0 or not isinstance(quantity, int):
            raise ValueError("Quantity must be a positive integer")
        if sku in self._items:
            existing = self._items[sku]
            self._items[sku] = LineItem(sku, existing.price, existing.quantity + quantity)
        else:
            self._items[sku] = LineItem(sku, product.price, quantity)

    def remove_item(self, sku: str) -> None:
        if sku not in self._items:
            raise ValueError(f"SKU '{sku}' not in cart")
        del self._items[sku]

    def total(self) -> float:
        return sum(item.subtotal() for item in self._items.values())

    def items(self) -> dict:
        return dict(self._items)
