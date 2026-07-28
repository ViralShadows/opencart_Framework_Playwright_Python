'''
End to End test case scenario
1. Register a new user
2. Logout
3. Login with the registered credentials
4. search and add a product to cart.
5. Verify cart contents
'''
import pytest
from playwright.sync_api import expect

from config import Config
from pages import registration_page, search_results_page, home_page, my_account_page
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.logout_page import LogoutPage
from pages.my_account_page import MyAccountPage
from pages.product_page import ProductPage
from pages.registration_page import RegistrationPage
from pages.search_results_page import SearchResultsPage
from utilis.random_data_util import RandomDataUtil

@pytest.mark.end_to_end
def test_end_to_end(page):
    #step1 :- Register a new account and capture the generated email
    registered_email,registered_password = perform_registration(page)
    print("Registration completed successfully")

    #step 2 = Logout after registration
    perform_logout(page)
    print("Logout completed successfully")

    #step 3 = Login with registered email
    perform_login(page, registered_email, registered_password)
    print("Login completed successfully")

    #step 4 = search product and add to cart
    add_product_to_cart(page)
    print("Product added to cart successfully")

    #step 5 = Verify cart details
    verify_shopping_cart(page)
    print("Shopping cart verified successfully")

#Helper function = Register a new user

def perform_registration(page):
    home_page = HomePage(page)
    registration_page = RegistrationPage(page)
    home_page.click_my_account()
    home_page.click_register()
    #fill registration form with random data
    random_data = RandomDataUtil()

    first_name = random_data.get_first_name()
    last_name = random_data.get_last_name()
    email = random_data.get_email()
    phone = random_data.get_phone_number()
    password = random_data.get_password()

    registration_page.set_first_name(first_name)
    registration_page.set_last_name(last_name)
    registration_page.set_email(email)
    registration_page.set_password(password)
    registration_page.set_telephone(phone)
    registration_page.set_confirm_password(password)
    registration_page.set_privacy_policy()
    registration_page.click_continue()

    #validate confirmation message
    confirmation_msg = registration_page.get_confirmation_msg()
    expect(confirmation_msg).to_have_text("Your Account Has Been Created!")
    return email,password

# Helper Function = Logout

def perform_logout(page):
    my_account = MyAccountPage(page)
    logout_page = LogoutPage(page)

    my_account.click_logout()
    expect(logout_page.get_continue_button()).to_be_visible(timeout=3000) #checks continue button on the logout page

    logout_page.click_continue() #navigates to homepage
    expect(page).to_have_title("Your Store") #Checks Home Page Exists with title

# Helper Function :- Login

def perform_login(page, email, password):
    home = HomePage(page)
    home.click_my_account()
    home.click_login()
    login = LoginPage(page)
    login.login(email, password)
    my_account = MyAccountPage(page)
    #verify successful login by checking 'my account' page presence
    expect(my_account.get_my_account_page_heading()).to_be_visible(timeout=3000)

#Helper Function = Search and add product to cart

def add_product_to_cart(page):
    product_name = Config.product_name
    quantity = Config.product_quantity

    #create page object instances
    home_page = HomePage(page)
    search_results_page = SearchResultsPage(page)

    #enter product name and click search
    home_page.enter_product_name(product_name)
    home_page.click_search()

    #verify that the search results page is displayed
    expect(search_results_page.get_search_results_page_header().to_be_visible(timeout=3000))

    #validate that the search results page is displayed
    expect(search_results_page.is_product_exist(product_name)).to_be_visible(timeout=3000)
    product_page = search_results_page.select_product(product_name)
    product_page.set_quantity(quantity)
    product_page.add_product_to_cart()

    #verify success message appears
    expect(product_page.get_confirmation_message()).to_be_visible(timeout=3000)

#helper function = verify shopping cart

def verify_shopping_cart(page):
    product_page = ProductPage(page)
    product_page.click_items_to_navigate_to_cart()

    shopping_cart = product_page.click_view_cart()
    config = Config()
    print("Navigated to shopping cart page")
    expect(shopping_cart.get_total_price()).to_have_text(config.total_price)





