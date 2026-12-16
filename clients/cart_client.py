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
    
    def change_quantity(self, cart_id: str, product_id: str, quantity: int) -> requests.Response:
        """Change the quantity of a product by its ID."""
        return requests.put(
            f"{self.base_url}/carts/{cart_id}/product/quantity",
            json={"product_id": product_id, "quantity": quantity},
            headers={"Accept": "application/json"},
            timeout=5
        )
    
    def delete_cart(self, cart_id: str) -> requests.Response:
        """Delete a cart by its ID."""
        return requests.delete(
            f"{self.base_url}/carts/{cart_id}",
            timeout=5
        )
    
    def remove_product(self, cart_id: str, product_id: str) -> requests.Response:
        """Remove a product by its ID."""
        """Delete a cart by its ID."""
        return requests.delete(
            f"{self.base_url}/carts/{cart_id}/product/{product_id}",
            timeout=5
        )