import pytest
import logging
from playwright.sync_api import Page

from src.pages.gap_home_page import GapHomePage

logger = logging.getLogger(__name__)

def test_search(page: Page):
    search_term = "Organic Cotton Poplin blue Shirt"
    gap_page = GapHomePage(page)
    gap_page.navigate()
    gap_page.enter_search_term(search_term=search_term)
    price = gap_page.get_product_price()
    logger.info(f"Price of {search_term} is: {price}")
    assert price > 0, f"Expected search results but found {price}"
