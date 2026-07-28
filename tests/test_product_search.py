'''
Test case = product search functionality
++++++++++++++++++++++++++++++++++++++++=
Test Steps
+++++++++++++++++++++++++++++++++++++++
1. Open the application in the browser
2. Locate the search box on the home page
3. Enter a valid product name (For example, "iphone") in the search box.
4. Click on the "Search" button.
5. Verify that the search results page is displayed.
6. Check if the searched product name appears in the list of search results.

Expected Results:
--------------------
The search results page should appear, and the searched product should be visible in the search results list.
'''
import pytest
from playwright.sync_api import expect
from pages.home_page import  HomePage
from pages.search_results_page import SearchResultsPage
from config import Config
import pytest

@pytest.mark.sanity
@pytest.mark.regression
def test_product_search(page):
    product_name = Config.product_name
    home_page = HomePage(page)
    search_results_page = SearchResultsPage(page)
    home_page.enter_product_name(product_name)
    home_page.click_search()
    expect(search_results_page.get_search_results_page_header()).to_be_visible(timeout=3000)
    expect(search_results_page.is_product_exist(product_name)).to_be_visible(timeout=3000)
