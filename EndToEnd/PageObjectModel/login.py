from selenium.webdriver.common.by import By

from util.browserutils import Browser


class Login(Browser):
    def __init__(self,driver,username,act_password):
        super().__init__(driver)
        self.driver = driver
        self.user_name = (By.CSS_SELECTOR,"#username")
        self.username = username
        self.password = (By.CSS_SELECTOR,"#password")
        self.act_password = act_password
        self.login_btn = (By.CSS_SELECTOR,"#signInBtn")

    def login_selenium(self):
        self.driver.find_element(*self.user_name).send_keys(self.username)
        self.driver.find_element(*self.password).send_keys(self.act_password)
        self.driver.find_element(*self.login_btn).click()