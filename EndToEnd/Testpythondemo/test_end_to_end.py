import json
import time

import pytest
from selenium.common import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.expected_conditions import alert_is_present
from selenium.webdriver.support.wait import WebDriverWait

from PageObjectModel.Shop import Shop_Purchase
from PageObjectModel.locations import location
from PageObjectModel.login import Login
from PageObjectModel.productQuantity import quantity

json_path = "./demodataloader/test_end_to_end.json"
with open(json_path) as f:
    data_dict = json.load(f)
    data_list = data_dict["data"]


@pytest.mark.parametrize("data_list_item", data_list)
class TestEndTOEnd:
    def test1_end_to_end(self, multibrowser, data_list_item):
        self.driver = multibrowser
        self.driver.get("https://rahulshettyacademy.com/loginpagePractise/")
        sign_in = Login(self.driver,data_list_item["UserName"],data_list_item["PassWord"])
        sign_in.login_selenium()
        print(sign_in.gettitle())
        print(sign_in.getbrowser())
        time.sleep(2)
    def test1_add_product(self):
        checkout_product = Shop_Purchase(self.driver,data_list_item["ProductName"])
        checkout_product.add_to_card_checkout()
        print(checkout_product.gettitle())
        print(checkout_product.getbrowser())
        time.sleep(2)
        product_quantity = quantity(self.driver)
        product_quantity.product_checkout(num=3)
        print(product_quantity.gettitle())
        print(product_quantity.getbrowser())
        time.sleep(2)
        purchase_product = location(self.driver)
        purchase_product.purchase()
        print(purchase_product.gettitle())
        print(purchase_product.getbrowser())
        time.sleep(5)


