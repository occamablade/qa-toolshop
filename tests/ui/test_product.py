"""UI tests for the Toolshop product catalog and shopping cart."""

import logging
import os
from decimal import Decimal

from dotenv import load_dotenv
from playwright.sync_api import Page, expect

from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage
from pages.product_page import ProductPage

load_dotenv()
logger = logging.getLogger(__name__)

SEARCH_TERM = "Pliers"
MISSING_PRODUCT_QUERY = "zzzz-no-such-product"
   

def _parse_price(text: str) -> Decimal:
    """Convert a displayed price such as $9.50 to a decimal number."""
    return Decimal(text.strip().removeprefix("$").replace(",", ""))


def test_user_can_find_product_by_name(page: Page) -> None:
    """Show matching products and open the selected result."""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    catalog.search(SEARCH_TERM)

    expect(catalog.search_completed_locator).to_be_visible()

    product_titles = catalog.search_result_titles
    names = [name.strip() for name in product_titles.all_text_contents()]
    logger.info("Read %d product names from the search results", len(names))
    assert names, "Search returned no products"

    for name in names:
        assert SEARCH_TERM.casefold() in name.casefold(), (
            f"Unexpected product in the search results: {name!r}"
        )

    card_title = product_titles.first
    expected_name = card_title.inner_text().strip()
    logger.info("Open search result %r", expected_name)
    card_title.click()

    product = ProductPage(page)
    expect(product.title_product_locator).to_have_text(expected_name)


def test_search_shows_no_results(page: Page) -> None:
    """Show an empty-results message when no product matches the search."""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    catalog.search(MISSING_PRODUCT_QUERY)

    expect(catalog.no_results_locator).to_be_visible()


def test_reset_search_restores_products(page: Page) -> None:
    """Restore catalog products after resetting a search with no matches."""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    catalog.search(MISSING_PRODUCT_QUERY)

    expect(catalog.no_results_locator).to_be_visible()
    catalog.reset_search()

    expect(catalog.product_titles_locator.first).to_be_visible()
    expect(catalog.no_results_locator).to_be_hidden()


def test_sort_products_by_price_desc(page: Page) -> None:
    """Display products in descending numeric price order."""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    catalog.sort_by_price_desc()
    
    price_texts = catalog.product_price_locator.all_text_contents()
    prices = [_parse_price(text) for text in price_texts]
    logger.info("Read %d prices from the sorted results", len(prices))

    assert len(set(prices)) >= 2, "Expected at least two distinct prices"
    assert prices == sorted(prices, reverse=True), (
        f"Prices are not sorted from high to low: {prices}"
    )


def test_user_can_add_product_to_cart(page: Page) -> None:
    """Put the selected product in the cart with quantity one."""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    expected_name = catalog.open_first_product()
    
    product = ProductPage(page)
    product.add_product_to_cart()
    
    cart = CartPage(page)
    cart.open_cart()

    expect(cart.product_titles_locator).to_have_count(1)
    expect(cart.product_titles_locator).to_have_text(expected_name)
    expect(cart.product_quantity_locator).to_have_value("1")


def test_cart_recalculates_line_total_when_quantity_changes(page: Page) -> None:
    """Update the line total when the product quantity changes from one to two."""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    catalog.open_first_product()
    
    product = ProductPage(page)
    product.add_product_to_cart()
    unit_price = _parse_price(product.unit_price_locator.inner_text())
    
    cart = CartPage(page)
    cart.open_cart()

    quantity = cart.product_quantity_locator
    cart_unit_price = cart.product_price_locator
    line_total = cart.line_price_locator

    expect(quantity).to_have_value("1")
    expect(cart_unit_price).to_have_text(f"${unit_price:,.2f}")
    expect(line_total).to_have_text(f"${unit_price:,.2f}")

    new_quantity = 2
    expected_total = unit_price * new_quantity
    logger.info("Set quantity to %d; expect $%s", new_quantity, expected_total)

    cart.change_quantity(new_quantity)
    expect(line_total).to_have_text(f"${expected_total:,.2f}")


def test_removing_last_product_empties_cart(page: Page) -> None:
    """Show the empty-cart message after removing the only product."""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    product_name = catalog.open_first_product()
    
    product = ProductPage(page)
    product.add_product_to_cart()
    
    cart = CartPage(page)
    cart.open_cart()

    expect(cart.product_titles_locator).to_have_count(1)

    cart.remove_product_from_cart(product_name)

    expect(cart.product_titles_locator).to_have_count(0)
    expect(cart.empty_cart_message).to_be_visible()


def test_cart_keeps_product_after_reload(page: Page) -> None:
    """Verifying that an item does not disappear from
    the cart after the page is reloaded"""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    product_name = catalog.open_first_product()
    
    product = ProductPage(page)
    product.add_product_to_cart()
    
    cart = CartPage(page)
    cart.open_cart()
    
    page.reload()
    expect(cart.product_titles_locator).to_have_count(1)
    expect(cart.product_titles_locator).to_have_text(product_name)
    expect(cart.product_quantity_locator).to_have_value("1")


def test_cart_keeps_updated_quantity_after_reload(page: Page):
    """Verify that the quantity of items in the cart
     is preserved after a page reload."""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    catalog.open_first_product()
    
    product = ProductPage(page)
    product.add_product_to_cart()

    cart = CartPage(page)
    cart.open_cart()
    cart.change_quantity(2)
    
    page.reload()
    
    expect(cart.product_quantity_locator).to_have_value("2")


def test_delete_one_product_from_several(page: Page):
    """Verify deleting one product from sereval in cart page"""
    catalog = CatalogPage(page)
    catalog.open(os.environ["BASE_URL_UI"])
    
    titles = catalog.product_titles_locator
    expect(titles.nth(1)).to_be_visible()
    products = ['Combination Pliers', 'Pliers']
    logger.info("Product for add to cart: %s", products)
    
    for product in products:
        catalog.open(os.environ["BASE_URL_UI"])
        catalog.open_product(product)
        product_page = ProductPage(page)
        product_page.add_product_to_cart()
    
    cart = CartPage(page)
    cart.open_cart()
    expect(cart.product_titles_locator).to_have_count(2)
    cart.remove_product_from_cart(products[0])
    expect(cart.product_titles_locator).to_have_count(1)
    expect(cart.product_titles_locator).to_have_text(products[1])
