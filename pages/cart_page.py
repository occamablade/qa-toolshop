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
        self.btn_delete_locator = page.locator("app-cart tbody a.btn-danger")
        
        self.empty_cart_message = page.get_by_text("The cart is empty. Nothing to display.", exact=True)
    
    def open_cart(self) -> None:
        """Open the cart."""
        logger.info("Open the cart")
        self.cart_locator.click()
        expect(self.product_titles_locator.first).to_be_visible()
    
    def change_quantity(self, new_quantity: int) -> None:
        """Change the product quantity."""
        self.product_quantity_locator.fill(str(new_quantity))
        self.product_quantity_locator.press("Tab")
    
    def remove_product_from_cart(self) -> None:
        """Remove the product from cart."""
        logger.info("Remove product from the cart")
        self.btn_delete_locator.click()
    