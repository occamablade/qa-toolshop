import httpx


class AsyncCartClient:
    def __init__(self, http_client: httpx.AsyncClient):
        self.http_client = http_client

    async def create_cart(self) -> httpx.Response:
        return await self.http_client.post("/carts")
    
    async def get_cart(self, cart_id: str) -> httpx.Response:
        return await self.http_client.get(f"/carts/{cart_id}")
    
    async def delete_cart(self, cart_id: str) -> httpx.Response:
        return await self.http_client.delete(f"/carts/{cart_id}")
    
    async def add_product(self, cart_id: str, product_id: str,
                          quantity: int) -> httpx.Response:
        return await self.http_client.post(
            f"/carts/{cart_id}",
            json={"product_id": product_id, "quantity": quantity},
            headers={"Accept": "application/json"}
        )
    