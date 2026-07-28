"""
Test case = User login Functionality
======================================
Test steps
=====================================
Test case 1: Verify Login with Invalid credentials
    1. Open the application in the browser
    2. Naviate to the "my account" menu on the homepage.
    3. Click on the Login link
    4. Enter an invalid email address and password
    5. Click on the login button
    6. Verify that an error message appears indicating invalid credentials

Expected result:
An error message should be displayed , and the user should not be logged in

Test case 2 : verify Login with valid credentials
    1. Open the application in the browser
    2. Navigate to the "my account" menu on the homepage.
    3. Click on the Login link
    4. Enter an valid email address and password
    5. Click on the login button
    6. Verify that the "My account" page is displayed after successful login

Expected result:
The "My Account" page should appear, confirming a successful login.
"""
import time

from pages import login_page
from pages import home_page
from pages import my_account_page
from playwright.sync_api import expect
from config import Config #configuration file holding credentials
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.my_account_page import MyAccountPage
import pytest

@pytest.mark.sanity
def test_invalid_user_login(page):
    home_page = HomePage(page)
    login_page = LoginPage(page)
    home_page.click_my_account()
    home_page.click_login()
    login_page.click_login()
    login_page.set_email(Config.invalid_email)
    login_page.set_password(Config.invalid_password)
    login_page.click_login()
    time.sleep(3)
    expect(login_page.get_login_error()).to_be_visible(timeout=3000)

def test_valid_user_login(page):
    home_page = HomePage(page)
    login_page = LoginPage(page)
    my_account_page = MyAccountPage(page)
    home_page.click_my_account()
    home_page.click_login()
    login_page.set_email(Config.email)
    login_page.set_password(Config.password)
    login_page.click_login()
    time.sleep(3)
    expect(my_account_page.get_my_account_page_heading()).to_be_visible(timeout=3000)
