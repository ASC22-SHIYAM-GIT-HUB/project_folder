from selenium.webdriver.common.by import By

from util.browserutils import Browser


class Shop_Purchase(Browser):
    def __init__(self, driver,product_name):
        super().__init__(driver)
        self.driver = driver
        self.products_locator = (By.XPATH, "//div[@class='card h-100']")
        self.product_name = product_name
        self.checkout = (By.CSS_SELECTOR, ".nav-link.btn.btn-primary")

    def add_to_card_checkout(self):
        products = self.driver.find_elements(*self.products_locator)
        for product in products:
            if product.find_element(by=By.XPATH, value="./div/h4/a").text == self.product_name:
                print(product.find_element(by=By.XPATH, value="./div/h4/a").get_attribute('class'))
                print(product.find_element(by=By.XPATH, value="./div/h4/a").get_attribute('href'))
                add_to_card = product.find_element(by=By.XPATH, value="./div/button")
                add_to_card.click()

        self.driver.find_element(*self.checkout).click()