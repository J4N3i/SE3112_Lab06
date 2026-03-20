class Product:
    """Value object representing a product in the catalog."""

    def __init__(self, sku: str, name: str, price: float):
        if not sku or not sku.strip():
            raise ValueError("SKU must not be empty")
        if not name or not name.strip():
            raise ValueError("Name must not be empty")
        if price < 0:
            raise ValueError("Price must be non-negative")
        self.sku = sku.strip()
        self.name = name.strip()
        self.price = price

    def __repr__(self):
        return f"Product(sku={self.sku!r}, name={self.name!r}, price={self.price})"


class Catalog:
    """Stores and retrieves products by SKU."""

    def __init__(self):
        self._products: dict[str, Product] = {}

    def add_product(self, product: Product) -> None:
        self._products[product.sku] = product

    def find_by_sku(self, sku: str):
        """Return Product or None if not found."""
        return self._products.get(sku)
