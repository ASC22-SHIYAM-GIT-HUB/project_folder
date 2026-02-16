import time

from selenium.webdriver.common.by import By

from PageObjectModel.Shop import Shop_Purchase
from util.browserutils import Browser


class quantity(Browser):
    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver
        self.quantity_locator = (By.CSS_SELECTOR, "tr td input[type='number']")
        self.checkout_product = (By.CSS_SELECTOR, '.btn.btn-success')

    def product_checkout(self,num):
        self.bar = self.driver.find_element(*self.quantity_locator)
        self.bar.clear()
        self.bar.send_keys(num)
        time.sleep(2)
        self.driver.find_element(*self.checkout_product).click()

