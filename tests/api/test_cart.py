import logging

import pytest
from dotenv import load_dotenv

from schemas.cart import CartResponse
from schemas.product import ProductsPageResponse

load_dotenv()
logger = logging.getLogger(__name__)

def test_create_cart(cart_client):
    """Verify that creating a cart returns a non-empty cart ID."""
    response = cart_client.create_cart()
    assert response.status_code == 201, response.text
    
    cart_id = response.json().get("id")
    assert isinstance(cart_id, str) and cart_id.strip(), response.text


def test_add_product_to_cart(client, cart_client, cart_id):
    """Verify that adding a product saves it in the cart with the requested quantity."""
    product_name = "Combination Pliers"
    response = client.search_products(product_name)
    assert response.status_code == 200, response.text
    
    results = ProductsPageResponse.model_validate(response.json(), strict=True)
    matches = [product for product in results.data if product.name == product_name]
    assert len(matches) == 1, f"Expected one match for {product_name!r}, got {len(matches)}"
    product_id = matches[0].id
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
def test_add_product_with_invalid_quantity_returns_422(client, cart_client, cart_id, quantity):
    """Verify that out-of-range quantities return HTTP 422 with a quantity error."""
    list_response = client.list_products()
    assert list_response.status_code == 200, list_response.text
    product_id = list_response.json()["data"][0]["id"]
    add_response = cart_client.add_product(cart_id, product_id, quantity)
    assert add_response.status_code == 422, add_response.text
    assert "quantity" in add_response.json()["errors"]
    get_cart_response = cart_client.get_cart(cart_id)
    assert get_cart_response.status_code == 200, get_cart_response.text
    assert get_cart_response.json()['cart_items'] == []


@pytest.mark.parametrize('new_quantity', [3, 5])
def test_change_quantity_in_cart(client, cart_client, cart_id, new_quantity):
    """Verify that updating a cart item's quantity persists the new value."""
    product_name = "Combination Pliers"
    response = client.search_products(product_name)
    assert response.status_code == 200, response.text
    
    results = ProductsPageResponse.model_validate(response.json(), strict=True)
    matches = [product for product in results.data if product.name == product_name]
    assert len(matches) == 1, f"Expected one match for {product_name!r}, got {len(matches)}"
    product_id = matches[0].id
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


def test_delete_cart_makes_it_unavailable(cart_client, cart_id):
    """Verify that deleting a cart makes it unavailable."""
    cart_delete_response = cart_client.delete_cart(cart_id)
    assert cart_delete_response.status_code == 204, cart_delete_response.text
    get_response = cart_client.get_cart(cart_id)
    assert get_response.status_code == 404, get_response.text
