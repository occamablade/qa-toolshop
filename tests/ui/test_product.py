"""UI tests for the Toolshop product catalog and shopping cart."""

import logging
import os
from decimal import Decimal

from dotenv import load_dotenv
from playwright.sync_api import Page, expect

load_dotenv()
logger = logging.getLogger(__name__)

SEARCH_TERM = "Pliers"
MISSING_PRODUCT_QUERY = "zzzz-no-such-product"


def _submit_search(page: Page, query: str) -> None:
    """Search the catalog for the supplied query."""
    logger.info("Search the catalog for %r", query)
    page.get_by_placeholder("Search").fill(query)
    page.get_by_role("button", name="Search", exact=True).click()


def _open_first_catalog_product(page: Page) -> str:
    """Open the first product in the test catalog and return its name."""
    page.goto(os.environ["BASE_URL_UI"])
    card_title = page.locator('[data-test="product-name"]').first
    product_name = card_title.inner_text().strip()
    logger.info("Open product %r", product_name)
    card_title.click()
    return product_name


def _add_product_and_open_cart(page: Page) -> None:
    """Add the current product and open the cart from the header."""
    logger.info("Add the product and open the cart")
    page.locator('[data-test="add-to-cart"]').click()
    expect(page.get_by_role("alert")).to_contain_text("Product added to shopping cart.")
    page.locator('[data-test="nav-cart"]').click()
    expect(page.locator('[data-test="product-title"]').first).to_be_visible()
    

def _parse_price(text: str) -> Decimal:
    """Convert a displayed price such as $9.50 to a decimal number."""
    return Decimal(text.strip().removeprefix("$").replace(",", ""))


def test_user_can_find_product_by_name(page: Page) -> None:
    """Show matching products and open the selected result."""
    page.goto(os.environ["BASE_URL_UI"])
    _submit_search(page, SEARCH_TERM)

    results = page.locator('[data-test="search_completed"]')
    expect(results).to_be_visible()

    product_titles = results.locator('[data-test="product-name"]')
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

    detail_title = page.locator('h1[data-test="product-name"]')
    expect(detail_title).to_have_text(expected_name)


def test_search_shows_no_results(page: Page) -> None:
    """Show an empty-results message when no product matches the search."""
    page.goto(os.environ["BASE_URL_UI"])
    _submit_search(page, MISSING_PRODUCT_QUERY)

    no_results = page.locator('[data-test="no-results"]')
    expect(no_results).to_be_visible()


def test_reset_search_restores_products(page: Page) -> None:
    """Restore catalog products after resetting a search with no matches."""
    page.goto(os.environ["BASE_URL_UI"])
    _submit_search(page, MISSING_PRODUCT_QUERY)

    no_results = page.locator('[data-test="no-results"]')
    expect(no_results).to_be_visible()

    logger.info("Reset the search")
    page.locator('[data-test="search-reset"]').click()

    product_titles = page.locator('[data-test="product-name"]')
    expect(product_titles.first).to_be_visible()
    expect(no_results).to_be_hidden()


def test_sort_products_by_price_desc(page: Page) -> None:
    """Display products in descending numeric price order."""
    page.goto(os.environ["BASE_URL_UI"])
    logger.info("Sort products by price from high to low")
    page.locator('[data-test="sort"]').select_option("price,desc")

    results = page.locator('[data-test="sorting_completed"]')
    expect(results).to_be_visible()

    price_texts = results.locator('[data-test="product-price"]').all_text_contents()
    prices = [_parse_price(text) for text in price_texts]
    logger.info("Read %d prices from the sorted results", len(prices))

    assert len(set(prices)) >= 2, "Expected at least two distinct prices"
    assert prices == sorted(prices, reverse=True), (
        f"Prices are not sorted from high to low: {prices}"
    )


def test_user_can_add_product_to_cart(page: Page) -> None:
    """Put the selected product in the cart with quantity one."""
    expected_name = _open_first_catalog_product(page)
    _add_product_and_open_cart(page)

    cart_titles = page.locator('[data-test="product-title"]')
    expect(cart_titles).to_have_count(1)
    expect(cart_titles).to_have_text(expected_name)
    expect(page.locator('[data-test="product-quantity"]')).to_have_value("1")


def test_cart_recalculates_line_total_when_quantity_changes(page: Page) -> None:
    """Update the line total when the product quantity changes from one to two."""
    _open_first_catalog_product(page)
    detail_price = page.locator('[data-test="unit-price"]')
    unit_price = _parse_price(detail_price.inner_text())
    _add_product_and_open_cart(page)

    quantity = page.locator('[data-test="product-quantity"]')
    cart_unit_price = page.locator('[data-test="product-price"]')
    line_total = page.locator('[data-test="line-price"]')

    expect(quantity).to_have_value("1")
    expect(cart_unit_price).to_have_text(f"${unit_price:,.2f}")
    expect(line_total).to_have_text(f"${unit_price:,.2f}")

    new_quantity = 2
    expected_total = unit_price * new_quantity
    logger.info("Set quantity to %d; expect $%s", new_quantity, expected_total)

    quantity.fill(str(new_quantity))
    quantity.press("Tab")
    expect(line_total).to_have_text(f"${expected_total:,.2f}")


def test_removing_last_product_empties_cart(page: Page) -> None:
    """Show the empty-cart message after removing the only product."""
    _open_first_catalog_product(page)
    _add_product_and_open_cart(page)

    cart_titles = page.locator('[data-test="product-title"]')
    expect(cart_titles).to_have_count(1)

    logger.info("Remove the only product from the cart")
    page.locator("app-cart tbody a.btn-danger").click()

    expect(cart_titles).to_have_count(0)
    empty_cart = page.get_by_text(
        "The cart is empty. Nothing to display.", exact=True
    )
    expect(empty_cart).to_be_visible()


def test_cart_keeps_product_after_reload(page: Page) -> None:
    """Verifying that an item does not disappear from
    the cart after the page is reloaded"""
    product = _open_first_catalog_product(page)
    _add_product_and_open_cart(page)
    
    page.reload()
    cart_titles = page.locator('[data-test="product-title"]')
    expect(cart_titles).to_have_count(1)
    expect(cart_titles).to_have_text(product)
    expect(page.locator('[data-test="product-quantity"]')).to_have_value("1")
