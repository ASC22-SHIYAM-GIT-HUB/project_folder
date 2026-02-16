import os
import re

import pytest
from selenium import webdriver
driver = None


def pytest_addoption(parser):
    parser.addoption('--browser_name', action="store", default="chrome", help='browser chrome/firebox')


@pytest.fixture(scope="module")
def multibrowser(request):
    global driver
    browser = request.config.getoption("--browser_name")

    if browser == "edge":
        driver = webdriver.Edge()
        # driver.implicitly_wait(5)
    elif browser == "chrome":
        options = webdriver.ChromeOptions()
        # Disable Chrome password manager to avoid the "Change your password" popup
        options.add_experimental_option("prefs", {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False
        })

        driver = webdriver.Chrome(options=options)
        # driver.implicitly_wait(5)

    driver.maximize_window()
    driver.implicitly_wait(10)

    yield driver
    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item):
    pytest_html = item.config.pluginmanager.getplugin("html")
    outcome = yield
    report = outcome.get_result()
    extra = getattr(report, "extra", [])

    if report.when == "call" and report.failed:
        reports_dir = os.path.join(os.path.dirname(__file__), "reports")
        os.makedirs(reports_dir, exist_ok=True)

        safe_name = re.sub(r"[^\w_.-]", "_", report.nodeid)
        file_name = safe_name + ".png"
        destination = os.path.join(reports_dir, file_name)

        driver.get_screenshot_as_file(destination)

        html = (
            '<div>'
            '<img src="./%s" '
            'style="width:300px;height:200px;" '
            'onclick="window.open(this.src)"/>'
            '</div>'
        ) % file_name

        extra.append(pytest_html.extras.html(html))

    report.extra = extra
