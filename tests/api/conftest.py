import os

import pytest

from clients.cart_client import CartClient
from clients.product_client import ProductsClient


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
