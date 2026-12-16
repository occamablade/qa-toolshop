import os

import pytest

from clients.cart_client import CartClient
from clients.product_client import ProductsClient
from schemas.product import ProductSummary
from tests.helpers import get_products_in_stock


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
    yield cart_id
    cart_delete_response = cart_client.delete_cart(cart_id)
    assert cart_delete_response.status_code == 204, cart_delete_response.text

@pytest.fixture
def product_in_stock(client) -> ProductSummary:
    return get_products_in_stock(client)[0]
