'''
Test case = User Logout functionality
++++++++++++++++++++++++++++++++++++++
Test steps
++++++++++++++++++++++++++++++++++++++
1. Open the application in the browser
2. Navigate to the "My Account" menu and click on "Login".:key
3. Enter valid user credentials (email and password)
4. Click on the "Login" button
5. Verify that the "my account" page is displayed
6. Click on the "Logout" link or button.
7. Verify that the logout confirmation page is displayed
8. Click the "Continue" button to return to the Home page.
9. Verify that the home page is displayed by checking its title.

Expected Results:
+++++++++++++++++
After logging out, the user should be redirected to the logout confirmation page.
clicking "Continue" should navigate back to the home page successfully.
'''
import pytest
from playwright.sync_api import expect

from pages import my_account_page
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.my_account_page import MyAccountPage
from config import Config
import pytest

@pytest.mark.regression
def test_user_logout(page):
    home_page = HomePage(page)
    my_account_page = MyAccountPage(page)
    home_page.click_my_account()
    home_page.click_login()
    login_page = LoginPage(page)
    login_page.click_login()
    login_page.set_email(Config.email)
    login_page.set_password(Config.password)
    login_page.click_login()
    expect(my_account_page.get_my_account_page_heading()).to_be_visible(timeout=3000)
    logout_page = my_account_page.click_logout()
    expect(logout_page.get_continue_button()).to_be_visible(timeout=3000)
    logout_page.click_continue()
    expect(page).to_have_title("Your Store")

