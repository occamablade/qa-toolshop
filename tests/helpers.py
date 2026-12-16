import pytest

from clients.product_client import ProductsClient
from schemas.product import ProductSummary


def get_products_in_stock(client: ProductsClient, count: int = 1) -> list[ProductSummary]:
    """Return the requested number of distinct in-stock products.

    Search catalog pages as needed and fail if there are too few matches.
    """
    if count < 1:
        raise ValueError("count must be at least 1")

    products: list[ProductSummary] = []
    seen_ids: set[str] = set()
    page = 1
    while True:
        response = client.list_products(page=page)
        assert response.status_code == 200, response.text
        payload = response.json()

        for raw in payload["data"]:
            if raw["in_stock"] is not True or raw["id"] in seen_ids:
                continue
            product = ProductSummary.model_validate(raw, strict=True)
            products.append(product)
            seen_ids.add(product.id)
            if len(products) == count:
                return products

        if page >= payload["last_page"]:
            pytest.fail(f"Expected {count} in-stock products, found {len(products)}")
        page += 1
