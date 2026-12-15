import logging
import os

import pytest
from dotenv import load_dotenv

from clients.product_client import ProductsClient
from schemas.product import ProductsPageResponse, ProductSummary

logger = logging.getLogger(__name__)
load_dotenv()

def test_get_products(client):
    response = client.list_products()
    assert response.status_code == 200, response.text

    data = response.json()['data']

    assert isinstance(data, list)
    assert data, "Expected at least one product"

    result = ProductsPageResponse.model_validate(response.json(), strict=True)
    assert result.data, "Catalog returned no products"


def test_product_search_by_id(client):
    """Verification that the test finds the product with the given id"""
    response = client.list_products()
    
    assert response.status_code == 200, response.text
    
    data = response.json()['data']
    assert data, "Catalog returned no products"
    id_product, name_product = data[0]["id"], data[0]["name"]
    client = ProductsClient(os.environ['BASE_URL'])
    response = client.get_product(id_product)
    details = response.json()
    assert response.status_code == 200, response.text
    assert id_product == details["id"]
    assert name_product == details["name"]


def test_get_missing_product_returns_404(client):
    """Verification that the test does not look for a missing product"""
    missing_product_id = "0" * 26
    response = client.get_product(missing_product_id)
    assert response.status_code == 404, response.text


def test_product_pages_do_not_overlap(client):
    """Verification that the product pages don't overlap"""
    response_first_page = client.list_products(page=1)
    response_second_page = client.list_products(page=2)
    assert response_first_page.status_code == 200, response_first_page.text
    assert response_second_page.status_code == 200, response_second_page.text
    catalog_first_page = ProductsPageResponse.model_validate(
        response_first_page.json(), strict=True
    )
    catalog_second_page = ProductsPageResponse.model_validate(
        response_second_page.json(), strict=True
    )
    assert catalog_first_page.current_page == 1
    assert catalog_second_page.current_page == 2
    assert catalog_first_page.data
    assert catalog_second_page.data
    first_ids = {id_product.id for id_product in catalog_first_page.data}
    second_ids = {id_product.id for id_product in catalog_second_page.data}
    assert len(first_ids) == len(catalog_first_page.data)
    assert len(second_ids) == len(catalog_second_page.data)
    assert first_ids.isdisjoint(second_ids)


def test_product_details_match_catalog_entry(client):
    """Verify that the product's ID, name and price match its catalog entry."""
    list_response = client.list_products()
    assert list_response.status_code == 200, list_response.text
    
    catalog = ProductsPageResponse.model_validate(
        list_response.json(), strict=True
    )
    assert catalog.data, "Catalog returned no products"
    expected = catalog.data[0]

    detail_response = client.get_product(expected.id)
    assert detail_response.status_code == 200, detail_response.text
    actual = ProductSummary.model_validate(
        detail_response.json(), strict=True
    )

    assert actual.id == expected.id
    assert actual.name == expected.name
    assert actual.price == expected.price


@pytest.mark.parametrize('query', ['Pliers', 'Hammer'])
def test_search_product(client, query):
    """Verification that the search product works."""
    search_response = client.search_products(query)
    assert search_response.status_code == 200, search_response.text
    catalog = ProductsPageResponse.model_validate(
        search_response.json(), strict=True
    )
    assert catalog.data, "Catalog returned no products"
    for product in catalog.data:
        assert query.lower() in product.name.lower(),\
            f'Product name: {product.name}, query: {query}'
        

def test_search_product_with_no_matches(client):
    """Verify that a search with no matches returns an empty list."""
    search_response = client.search_products('zzzz-no-such-product')
    assert search_response.status_code == 200, search_response.text
    catalog = ProductsPageResponse.model_validate(
        search_response.json(), strict=True
    )
    assert not catalog.data, "Catalog returned products"
