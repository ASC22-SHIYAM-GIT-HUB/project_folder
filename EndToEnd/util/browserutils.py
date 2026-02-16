
class Browser:
    def __init__(self,driver):
        self.driver = driver

    def gettitle(self):
        return self.driver.title

    def getbrowser(self):
        return self.driver.current_url