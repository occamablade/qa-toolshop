import logging
import os

from playwright.sync_api import Page, expect

from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()


def test_user_can_find_product_by_name(page: Page):
    page.goto(os.environ['BASE_URL_UI'])
    page.get_by_placeholder('Search').fill("Pliers")
    page.get_by_role('button', name="Search").click()
    
    results = page.locator('[data-test="search_completed"]')
    expect(results).to_be_visible()
    
    names = results.locator('[data-test="product-name"]').all_text_contents()
    assert names, "Поиск не вернул ни одного товара"
    
    for name in names:
        assert "pliers" in name.lower(), f"Лишний товар в выдаче: {name.strip()}"
    
    card_title = results.locator('[data-test="product-name"]').first
    expected_name = card_title.inner_text().strip()
    card_title.click()
    
    detail_title = page.locator('[data-test="product-name"]')
    expect(detail_title).to_have_text(expected_name)


def test_search_shows_no_results(page: Page):
    page.goto(os.environ['BASE_URL_UI'])
    page.get_by_placeholder('Search').fill("zzzz-no-such-product")
    page.get_by_role('button', name="Search").click()
    
    results = page.locator('[data-test="no-results"]')
    expect(results).to_be_visible()


def test_reset_search_restores_products(page: Page):
    page.goto(os.environ['BASE_URL_UI'])
    page.get_by_placeholder('Search').fill("zzzz-no-such-product")
    page.get_by_role('button', name="Search").click()
    
    results = page.locator('[data-test="no-results"]')
    expect(results).to_be_visible()
    
    page.locator('[data-test="search-reset"]').click()
    expect(page.locator('[data-test="search-query"]')).to_have_value("")
    expect(page.locator('[data-test="product-name"]').first).to_be_visible()