import pytest
import logging
from playwright.sync_api import Page

from src.pages.bestbuy_home_page import BestBuyHomePage

logger = logging.getLogger(__name__)

def test_search(page: Page):
    search_term = "Apple Watch"
    bestbuy_page = BestBuyHomePage(page)
    bestbuy_page.navigate()
    bestbuy_page.search(search_term=search_term)
    search_count = bestbuy_page.get_search_result_count()
    logger.info(f"Found {search_count} results for the term: {search_term}")
    assert search_count > 0, f"Expected search results but found {search_count}"
