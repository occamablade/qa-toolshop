import logging

from playwright.sync_api import Page

logger = logging.getLogger(__name__)


class CatalogPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.no_results_locator = page.locator('[data-test="no-results"]')
        self.product_titles_locator = page.locator('[data-test="product-name"]')
        self.reset_search_locator = page.locator('[data-test="search-reset"]')
        self.search_completed_locator = page.locator('[data-test="search_completed"]')
        self.add_product_to_cart_locator = page.locator('[data-test="add-to-cart"]')
        self.cart_item_locator = page.locator('[data-test="nav-cart"]')
    
    def open(self, base_url: str) -> None:
        """Open the catalog."""
        self.page.goto(base_url)
    
    def search(self, query: str) -> None:
        """Search the catalog for the supplied query."""
        logger.info("Search the catalog for %r", query)
        self.page.get_by_placeholder("Search").fill(query)
        self.page.get_by_role("button", name="Search", exact=True).click()
    
    def reset_search(self) -> None:
        """Reset the search."""
        logger.info("Reset the search")
        self.reset_search_locator.click()
