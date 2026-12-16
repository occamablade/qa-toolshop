import os
from typing import Any

import pytest

from clients.cart_client import CartClient
from clients.product_client import ProductsClient
from schemas.product import ProductSummary


@pytest.fixture
def client():
    return ProductsClient(os.environ['BASE_URL'])

@pytest.fixture
def cart_client():
    return CartClient(os.environ['BASE_URL'])

@pytest.fixture
def cart_id(cart_client):
    response = cart_client.create_cart()
    assert response.status_code == 201, response.text
    cart_id = response.json().get("id")
    assert cart_id
    return cart_id

@pytest.fixture
def product_in_stock(client) -> ProductSummary | None:
    response = client.list_products()
    assert response.status_code == 200, response.text

    for product in response.json()["data"]:
        if product["in_stock"] is True:
            return ProductSummary.model_validate(product, strict=True)

    pytest.fail("No in-stock product found on the first catalog page")
