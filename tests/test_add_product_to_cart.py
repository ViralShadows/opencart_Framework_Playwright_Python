'''
Test Case = Add product to Cart
================================
Manual Test steps
===============================
1. Open the application in the browser
2. Locate the search box on the homepage
3. Enter a valid product name (eg. "iphone") and click the search button.
4. Verify that the search results page displays products matching the entered name
5. Select the desired product from the list.
6. On the product page, update the product quantity (eg. 2)
7. Click on the "Add to cart" button.
8. Verify that a success confirmation message is displayed indicating the product
has been successfully added to the cart.

Expected result:
-------------------
The product should be successfully added to the shopping cart and a visible confirmation message should appear
'''
from asyncio import timeout

import pytest
from playwright.sync_api import expect
from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage
from pages.product_page import ProductPage
from pages.shopping_cart_page import ShoppingCartPage
from config import Config

@pytest.mark.regression
def test_add_product_to_cart(page):
    home_page = HomePage(page)
    search_results_page = SearchResultsPage(page)
    product_name = Config.product_name
    quantity = Config.product_quantity
    home_page.enter_product_name(product_name)
    home_page.click_search()
    product_page = search_results_page.select_product(product_name)
    product_page.set_quantity(quantity)
    product_page.add_to_cart()
    expect(product_page.get_confirmation_message()).to_be_visible(timeout=3000)
    