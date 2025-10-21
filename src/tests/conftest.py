import pytest
import logging
from pathlib import Path
from datetime import datetime
from playwright.sync_api import expect

# Configure logging to show INFO level by default
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def pytest_addoption(parser):
    """Register custom command line options: --expect-timeout"""
    parser.addoption(
        "--expect-timeout",
        action="store",
        default=10000,
        type=int,
        help="Set timeout for expect assertions in milliseconds (default: 10000)"
    )


@pytest.fixture(scope="session")
def browser_context_args():
    """Configure browser context settings"""
    return {
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": True,
    }


@pytest.fixture(scope="session", autouse=True)
def configure_expect_timeout(request):
    """Set default timeout for expect assertions"""
    timeout = request.config.getoption("--expect-timeout")
    expect.set_options(timeout=timeout)


@pytest.fixture(scope="function")
def context(browser):
    """Create a new browser context for each test"""
    context = browser.new_context()
    yield context
    context.close()


@pytest.fixture(scope="function")
def page(context, request):
    """Create a new page for each test with screenshot on failure"""
    page = context.new_page()
    yield page
    
    # Capture screenshot on test failure
    if request.node.rep_call.failed:
        # Create screenshots directory if it doesn't exist
        screenshot_dir = Path("screenshots")
        screenshot_dir.mkdir(exist_ok=True)
        
        # Generate screenshot filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        test_name = request.node.name
        screenshot_path = screenshot_dir / f"{test_name}_{timestamp}.png"
        
        # Take screenshot
        page.screenshot(path=str(screenshot_path))
        logging.info(f"Screenshot saved: {screenshot_path}")
    
    page.close()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test result for screenshot on failure"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
