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