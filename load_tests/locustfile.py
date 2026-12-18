from idlelib import query

from locust import HttpUser, between, task


class CatalogUser(HttpUser):
    wait_time = between(1, 2)

    @task(3)
    def list_products(self):
        with self.client.get("/products", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Expected HTTP 200, got {response.status_code}")
                return

            try:
                body = response.json()
            except ValueError:
                response.failure("Response is not valid JSON")
                return

            products = body.get("data") if isinstance(body, dict) else None
            if not isinstance(products, list) or not products:
                response.failure("Expected a non-empty list in 'data'")
                
    @task(1)
    def search_products(self):
        query = "Pliers"
        with self.client.get("/products/search", params={"q": query},
                             catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Expected HTTP 200, got {response.status_code}")
                return
            
            try:
                body = response.json()
            except ValueError:
                response.failure("Response is not valid JSON")
                return
            
            searched_products = body.get("data") if isinstance(body, dict) else None
            if not isinstance(searched_products, list) or not searched_products:
                response.failure("Expected a non-empty list in 'data'")
                return
            
            for product in searched_products:
                name = product.get("name") if isinstance(product, dict) else None
                if not isinstance(name, str) or query.lower() not in name.lower():
                    response.failure(f"Expected {query!r} in product name, got {name!r}")
                    return