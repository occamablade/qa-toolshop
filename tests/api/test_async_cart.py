import asyncio
import os

import httpx
import pytest
import pytest_asyncio
from dotenv import load_dotenv

from clients.async_cart_client import AsyncCartClient


@pytest_asyncio.fixture
async def async_cart_client():
    load_dotenv()
    async with httpx.AsyncClient(
        base_url=os.environ["BASE_URL"], timeout=5.0
    ) as http_client:
        yield AsyncCartClient(http_client)


@pytest_asyncio.fixture
async def async_cart_id(async_cart_client):
    created = await async_cart_client.create_cart()
    assert created.status_code == 201, created.text
    cart_id = created.json()["id"]
    assert cart_id, created.text

    yield cart_id
    deleted = await async_cart_client.delete_cart(cart_id)
    assert deleted.status_code == 204, deleted.text


@pytest_asyncio.fixture
async def async_cart_ids(async_cart_client):
    ids = []
    try:
        for _ in range(2):
            created = await async_cart_client.create_cart()
            assert created.status_code == 201, created.text
            cart_id = created.json()["id"]
            assert cart_id, created.text
            ids.append(cart_id)
        yield ids
    finally:
        for cart_id in dict.fromkeys(ids):
            deleted = await async_cart_client.delete_cart(cart_id)
            assert deleted.status_code == 204, deleted.text


@pytest.mark.asyncio
async def test_created_cart_can_be_read(async_cart_client, async_cart_id):
    fetched = await async_cart_client.get_cart(async_cart_id)
    assert fetched.status_code == 200, fetched.text
    

@pytest.mark.asyncio
async def test_concurrent_updates_keep_carts_independent(async_cart_client, async_cart_ids,
                                                         product_in_stock):
    first_id, second_id = async_cart_ids
    assert first_id != second_id

    product_id = product_in_stock.id
    added_first, added_second = await asyncio.gather(
        async_cart_client.add_product(first_id, product_id, 1),
        async_cart_client.add_product(second_id, product_id, 2),
    )
    assert added_first.status_code == 200, added_first.text
    assert added_second.status_code == 200, added_second.text

    first, second = await asyncio.gather(
        async_cart_client.get_cart(first_id),
        async_cart_client.get_cart(second_id),
    )

    assert first.status_code == 200, first.text
    assert second.status_code == 200, second.text

    for response, expected_quantity in [(first, 1), (second, 2)]:
        items = response.json()["cart_items"]
        assert len(items) == 1, items
        assert items[0]["product_id"] == product_id, items
        assert items[0]["quantity"] == expected_quantity, items
