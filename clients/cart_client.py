import requests


class CartClient:
    
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")
    
    def create_cart(self) -> requests.Response:
        """Create a new cart."""
        return requests.post(
            f"{self.base_url}/carts",
            timeout=5
        )

    def add_product(self, cart_id: str, product_id: str,
                    quantity: int) -> requests.Response:
        """Add a product to the cart."""
        return requests.post(
            f"{self.base_url}/carts/{cart_id}",
            json={"product_id": product_id, "quantity": quantity},
            headers={"Accept": "application/json"},
            timeout=5
        )

    def get_cart(self, cart_id: str) -> requests.Response:
        """Get a cart by its ID."""
        return requests.get(
            f"{self.base_url}/carts/{cart_id}",
            timeout=5
        )
    