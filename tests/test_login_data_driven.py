import time
import pytest
from pages import login_page
from pages import home_page
from pages import my_account_page
from playwright.sync_api import expect
from config import Config #configuration file holding credentials
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.my_account_page import MyAccountPage
from utilis.data_reader_util import read_json_data, read_csv_data, read_excel_data
import pytest
#load/read the data from the test data files
csv_data = read_csv_data("testdata/logindata.csv")
#json_data = read_json_data("testdata/logindata.json")
#excel_data = read_excel_data("testdata/logindata.xlsx")
#from files when we call data as read then it is carried in the form of list in the program

@pytest.mark.datadriven
@pytest.mark.parametrize("testName,email,password,expected", csv_data) #just replace csv_data with whatever data format (json ,csv etc) is being used and remaining is same
def test_login_data_driven(page,testName,email,password,expected): # even though we dont use parameter below we have to specify here and in above line.
    home_page = HomePage(page)
    login_page = LoginPage(page)
    my_account_page = MyAccountPage(page)
    home_page.click_my_account()
    home_page.click_login()
    login_page.click_login()
    login_page.login(email,password)
    time.sleep(3)
    if expected == "success":
        expect(my_account_page.get_my_account_page_heading()).to_be_visible(timeout=3000)
    else:
        expect(login_page.get_login_error()).to_be_visible(timeout=3000)