import logging

import requests

logger = logging.getLogger(__name__)


class ProductsClient:

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def list_products(self, page: int = 1) -> requests.Response:
        """Response to /products"""
        return requests.get(
            f"{self.base_url}/products",
            params={"page": page},
            timeout=5,
        )
    
    def get_product(self, product_id: str) -> requests.Response:
        """Response to /products/{product_id}"""
        return requests.get(
            f"{self.base_url}/products/{product_id}",
            timeout=5
        )
    
    def search_products(self, query: str) -> requests.Response:
        """Search products by query"""
        return requests.get(
            f"{self.base_url}/products/search",
            timeout=5,
            params={"q": query},
        )
    