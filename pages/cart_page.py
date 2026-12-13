import logging

from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


class CartPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.cart_locator = page.locator('[data-test="nav-cart"]')
    
    def open_cart(self) -> None:
        """Open the cart."""
        logger.info("Open the cart")
        self.cart_locator.click()
        expect(self.page.locator('[data-test="product-title"]').first).to_be_visible()