import logging

from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


class CartPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.cart_locator = page.locator('[data-test="nav-cart"]')
        self.product_titles_locator = page.locator('[data-test="product-title"]')
        self.product_quantity_locator = page.locator('[data-test="product-quantity"]')
        self.product_price_locator = page.locator('[data-test="product-price"]')
        self.line_price_locator = page.locator('[data-test="line-price"]')
    
    def open_cart(self) -> None:
        """Open the cart."""
        logger.info("Open the cart")
        self.cart_locator.click()
        expect(self.product_titles_locator.first).to_be_visible()