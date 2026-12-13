import logging

from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


class ProductPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.title_product_locator = page.locator('h1[data-test="product-name"]')
        self.add_product_to_cart_locator = page.locator('[data-test="add-to-cart"]')
        self.unit_price_locator = page.locator('[data-test="unit-price"]')
        

    def add_product_to_cart(self) -> None:
        """Add the current product to cart."""
        logger.info("Add the product to cart")
        self.add_product_to_cart_locator.click()
        expect(self.page.get_by_role("alert")).to_contain_text("Product added to shopping cart.")
