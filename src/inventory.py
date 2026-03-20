from abc import ABC, abstractmethod
from src.product import Catalog
from src.cart import LineItem


class InventoryGateway(ABC):
    """Interface for inventory queries — swap real/fake via DI."""

    @abstractmethod
    def get_available(self, sku: str) -> int:
        ...


class InventoryAwareCart:
    """Cart that checks inventory before adding items."""

    def __init__(self, catalog: Catalog, inventory: InventoryGateway):
        self._catalog = catalog
        self._inventory = inventory
        self._items: dict[str, LineItem] = {}

    def add_item(self, sku: str, quantity: int) -> None:
        product = self._catalog.find_by_sku(sku)
        if product is None:
            raise ValueError(f"Product '{sku}' not found in catalog")
        if quantity <= 0 or not isinstance(quantity, int):
            raise ValueError("Quantity must be a positive integer")
        available = self._inventory.get_available(sku)
        current_qty = self._items[sku].quantity if sku in self._items else 0
        if current_qty + quantity > available:
            raise ValueError(
                f"Insufficient inventory for '{sku}': "
                f"requested {current_qty + quantity}, available {available}"
            )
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
