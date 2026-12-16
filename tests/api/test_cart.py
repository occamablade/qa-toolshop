import logging

import pytest
from dotenv import load_dotenv

from schemas.cart import CartResponse
from tests.helpers import get_products_in_stock

load_dotenv()
logger = logging.getLogger(__name__)

def test_create_cart(cart_client):
    """Verify that creating a cart returns a non-empty cart ID."""
    response = cart_client.create_cart()
    assert response.status_code == 201, response.text
    
    id_cart = response.json().get("id")
    assert isinstance(id_cart, str) and id_cart.strip(), response.text


def test_add_product_to_cart(cart_client, cart_id, product_in_stock):
    """Verify that adding a product saves it in the cart with the requested quantity."""
    product_id = product_in_stock.id
    quantity = 1
    add_response = cart_client.add_product(cart_id, product_id, quantity)
    assert add_response.status_code == 200, add_response.text
    get_cart_response = cart_client.get_cart(cart_id)
    assert get_cart_response.status_code == 200, get_cart_response.text
    cart = CartResponse.model_validate(
        get_cart_response.json(), strict=True
    )
    assert len(cart.cart_items) == 1, cart.cart_items
    item = cart.cart_items[0]
    assert item.product_id == product_id
    assert item.quantity == quantity


@pytest.mark.parametrize('quantity', [0, 100])
def test_add_product_with_invalid_quantity_returns_422(cart_client, cart_id, quantity, product_in_stock):
    """Verify that out-of-range quantities return HTTP 422 with a quantity error."""
    product_id = product_in_stock.id
    add_response = cart_client.add_product(cart_id, product_id, quantity)
    assert add_response.status_code == 422, add_response.text
    assert "quantity" in add_response.json()["errors"]
    get_cart_response = cart_client.get_cart(cart_id)
    assert get_cart_response.status_code == 200, get_cart_response.text
    assert get_cart_response.json()['cart_items'] == []


@pytest.mark.parametrize('new_quantity', [3, 5])
def test_change_quantity_in_cart(cart_client, cart_id, new_quantity, product_in_stock):
    """Verify that updating a cart item's quantity persists the new value."""
    product_id = product_in_stock.id
    quantity = 1
    add_response = cart_client.add_product(cart_id, product_id, quantity)
    assert add_response.status_code == 200, add_response.text
    update_response = cart_client.change_quantity(cart_id, product_id, new_quantity)
    assert update_response.status_code == 200, update_response.text
    
    cart_response = cart_client.get_cart(cart_id)
    assert cart_response.status_code == 200, cart_response.text
    cart = CartResponse.model_validate(cart_response.json(), strict=True)
    assert len(cart.cart_items) == 1, cart.cart_items
    item = cart.cart_items[0]
    assert item.product_id == product_id
    assert item.quantity == new_quantity


def test_delete_cart_makes_it_unavailable(cart_client):
    """Verify that deleting a cart makes it unavailable."""
    cart_create_response = cart_client.create_cart()
    assert cart_create_response.status_code == 201, cart_create_response.text
    id_cart = cart_create_response.json()["id"]
    cart_delete_response = cart_client.delete_cart(id_cart)
    assert cart_delete_response.status_code == 204, cart_delete_response.text
    get_response = cart_client.get_cart(id_cart)
    assert get_response.status_code == 404, get_response.text


def test_remove_one_product_from_cart(client, cart_client, cart_id):
    """Verify that removing a product from cart works as expected."""
    to_remove, to_keep = get_products_in_stock(client, 2)
    for product in [to_remove, to_keep]:
        add_product_response = cart_client.add_product(cart_id, product.id, 1)
        assert add_product_response.status_code == 200, add_product_response.text
    remove_product_response = cart_client.remove_product(cart_id, to_remove.id)
    assert remove_product_response.status_code == 204, remove_product_response.text
    cart_response = cart_client.get_cart(cart_id)
    CartResponse.model_validate(cart_response.json(), strict=True)
    assert cart_response.json()["cart_items"][0]["quantity"] == 1
    assert cart_response.json()["cart_items"][0]["product_id"] == to_keep.id
    