import re
from playwright.sync_api import Page, expect

class BestBuyHomePage:
    def __init__(self, page: Page):
        """
        Initialize the BestBuyHomePage object
        """
        self.page = page
        self.url = "https://www.bestbuy.com/"

        self.search_input = page.locator('#autocomplete-search-bar')
        self.search_results_title = page.locator('.results-title')


    def navigate(self):
        """
        Navigate to the BestBuy homepage
        """
        self.page.goto(self.url)
        self.verify_search_input()

    def verify_search_input(self):
        expect(self.search_input).to_be_visible()
        expect(self.search_input).to_be_attached()
        expect(self.search_input).to_be_editable()

    def verify_search_results(self):
        self.page.wait_for_load_state('domcontentloaded', timeout=10000)
        expect(self.search_results_title).to_be_visible()
    def search(self, search_term):
        self.page.wait_for_load_state('domcontentloaded', timeout=15000)
        # Wait for page to be fully loaded - not just DOM
        self.page.wait_for_load_state('load', timeout=15000)

        self.verify_search_input()

        self.search_input.clear()
        # Type like a real user with 100ms delay between keystrokes
        self.search_input.type(search_term, delay=100)
        self.search_input.press('Enter')
        self.verify_search_results()


    def get_search_result_count(self):
        """Extract the count from search result text """
        self.verify_search_results()
        result_text = self.search_results_title.text_content()
        # Extract the number from text => number of results
        match = re.search(r'(\d+)', result_text)
        if match:
            return int(match.group(1))
        return 0


