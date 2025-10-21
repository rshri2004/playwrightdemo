import re
from playwright.sync_api import Page, expect


class GapHomePage:
    """Page Object for the Gap homepage"""
    
    def __init__(self, page: Page):
        """
        Initialize the GapHomePage object
        """
        self.page = page
        self.url = "https://www.gap.com/"

        # Page elements
        self.sign_in_header_closed = page.locator('.account-container-closed')
        self.one_trust_close_button = page.locator('.onetrust-close-btn-handler.banner-close-button')
        self.search_input = page.locator('input[type="search"]')
        self.search_button = page.get_by_label("search")
        self.search_result_count_text = page.locator('div[data-testid="plp-grid-header-items-count"]')
        self.popup_dialog = page.locator('div[data-testid="dynamic-modal-content"]')
        self.popup_close_button = page.locator('button[aria-label="close email sign up modal"]')
        self.product_name = page.locator('.plp_product-info .plp_product-card-name').first
        self.product_price = page.locator('.plp_product-info .plp_product-card-price').first

    def navigate(self):
        """
        Navigate to the Gap homepage
        """
        self.page.goto(self.url)
        self.page.wait_for_load_state('domcontentloaded', timeout=15000)
        # Wait for page to be fully loaded - not just DOM
        self.page.wait_for_load_state('load', timeout=15000)
        self.verify_sign_in_header()
        self.verify_one_trust_close_button()
        self.click_one_trust_close_button()


    def verify_one_trust_close_button(self):
        expect(self.one_trust_close_button).to_be_visible()
        expect(self.one_trust_close_button).to_be_attached()

    def click_one_trust_close_button(self):
        self.one_trust_close_button.click()
    def verify_sign_in_header(self):
        """Verify the Sign In header is visible"""
        expect(self.sign_in_header_closed).to_be_visible()

    def verify_search_input(self):
        expect(self.search_input).to_be_visible()
        expect(self.search_input).to_be_attached()
        expect(self.search_input).to_be_editable()

    def close_popup_if_visible(self):
        """Close the email signup popup if it appears"""
        try:
            # Check if popup is visible
            if self.popup_dialog.is_visible():
                # Try to click the close button
                if self.popup_close_button.is_visible():
                    self.popup_close_button.click(timeout=3000)
                    # Wait for popup to disappear
                    self.popup_dialog.wait_for(state='hidden', timeout=5000)
                    self.page.wait_for_timeout(500)
        except Exception as e:
            # Popup not present or already closed, continue
            pass

    def verify_search_result(self):
        expect(self.search_result_count_text).to_be_visible()
        expect(self.search_result_count_text).to_be_attached()

    def get_search_result_count(self):
        """Extract the count from search result text """
        # Close popup first if it's blocking the results
        self.close_popup_if_visible()
        self.verify_search_result()
        result_text = self.search_result_count_text.text_content()
        # Extract the number from text like "27 results"
        match = re.search(r'(\d+)', result_text)
        if match:
            return int(match.group(1))
        return 0

    def enter_search_term(self, search_term):
        self.page.wait_for_load_state('domcontentloaded', timeout=15000)
        # Wait for page to be fully loaded - not just DOM
        self.page.wait_for_load_state('load', timeout=15000)

        # Additionally wait for network to be idle
        self.verify_search_input()
        # Clear any existing text first
        self.search_input.clear()
        # Type like a real user with 100ms delay between keystrokes
        self.search_input.type(search_term, delay=100)

        # Verify the full text was entered
        input_value = self.search_input.input_value()
        if input_value != search_term:
            # Retry if text didn't enter correctly
            self.search_input.clear()
            self.search_input.fill(search_term)
        self.search_input.press('Enter')
        # Wait for navigation to complete
        self.page.wait_for_load_state('domcontentloaded', timeout=10000)
        # Close popup if it appears
        self.close_popup_if_visible()
        self.verify_search_result()

    def get_product_price(self):
        self.page.wait_for_load_state('domcontentloaded')
        expect(self.product_name).to_be_visible()
        expect(self.product_price).to_be_attached()

        result_text = self.product_price.text_content()
        # Extract the number from text like "27 results"
        match = re.search(r'(\d+(?:\.\d+)?)', result_text)
        if match:
            return float(match.group(1))
        return 0