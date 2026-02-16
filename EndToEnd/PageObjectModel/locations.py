from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait

from util.browserutils import Browser


class location(Browser):
    def __init__(self,driver):
        super().__init__(driver)
        self.driver = driver
        self.location_locator = (By.XPATH, "//input[@type='text']")
        self.collect_locations = (By.CSS_SELECTOR, "div[class='suggestions'] ul li  a")
        self.consent_box = (By.CSS_SELECTOR, '.checkbox.checkbox-primary')
        self.purchase_button = (By.XPATH, "//input[@type='submit']")
        self.key = "ind"
        self.country = "India"

    def purchase(self):
        self.driver.find_element(*self.location_locator).send_keys(self.key)
        wait = WebDriverWait(self.driver, 10)
        countries = wait.until(
        expected_conditions.presence_of_all_elements_located(self.collect_locations))
        print(len(countries))
        for country in countries:
            print(country.text)
            if country.text == self.country:
                country.click()
                break
        self.driver.find_element(*self.consent_box).click()
        self.driver.find_element(*self.purchase_button).click()