import logging

from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


class CatalogPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.no_results_locator = page.locator('[data-test="no-results"]')
        self.product_titles_locator = page.locator('[data-test="product-name"]')
        self.reset_search_locator = page.locator('[data-test="search-reset"]')
        self.search_completed_locator = page.locator('[data-test="search_completed"]')
        self.search_result_titles = self.search_completed_locator.locator(
            '[data-test="product-name"]'
        )
        self.sort_by_locator = page.locator('[data-test="sort"]')
        self.sort_completed_locator = page.locator('[data-test="sorting_completed"]')
        self.product_price_locator = page.locator('[data-test="product-price"]')
    
    def open(self, base_url: str) -> None:
        """Open the catalog."""
        self.page.goto(base_url)
    
    def open_first_product(self) -> str:
        """Open the first product in the test catalog and return its name."""
        card_title = self.product_titles_locator.first
        product_name = card_title.inner_text().strip()
        logger.info("Open product %r", product_name)
        card_title.click()
        return product_name
    
    def open_product(self, name: str):
        """Open product for name."""
        card_title = self.product_titles_locator.get_by_text(name, exact=True)
        logger.info("Open product %r", name)
        card_title.click()
    
    def search(self, query: str) -> None:
        """Search the catalog for the supplied query."""
        logger.info("Search the catalog for %r", query)
        self.page.get_by_placeholder("Search").fill(query)
        self.page.get_by_role("button", name="Search", exact=True).click()
    
    def reset_search(self) -> None:
        """Reset the search."""
        logger.info("Reset the search")
        self.reset_search_locator.click()

    def sort_by_price_desc(self) -> None:
        """Sort by price desc."""
        logger.info("Sort products by price from high to low")
        self.sort_by_locator.select_option("price,desc")
        expect(self.sort_completed_locator).to_be_visible()
