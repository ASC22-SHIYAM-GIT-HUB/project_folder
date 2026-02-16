import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

# Define global constants
URL = "https://www.amazon.in"
SEARCH_TERM = "Samsung TV"
SCREENSHOT_DIR = "./screenshots"
REPORT_FILE = "./reports/test_report.html"

# Ensure directories exist
os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)

# Define test cases
test_cases = [
    {
        "id": "TC001",
        "description": "Search for a product using the search bar",
        "steps": [
            "Locate the search bar",
            "Enter the search term",
            "Submit the search"
        ],
        "status": "Fail",
        "screenshots": []
    },
    {
        "id": "TC002",
        "description": "Sort the search results by Price: Low to High",
        "steps": [
            "Locate the sort dropdown",
            "Select 'Price: Low to High'"
        ],
        "status": "Fail",
        "screenshots": []
    },
    {
        "id": "TC003",
        "description": "Open the first product and attempt to add it to the wishlist",
        "steps": [
            "Locate all product results",
            "Click the first product title link",
            "Locate and click the add-to-list button"
        ],
        "status": "Fail",
        "screenshots": []
    }
]

def take_screenshot(driver, name):
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    filename = f"{name}_{timestamp}.png"
    path = os.path.join(SCREENSHOT_DIR, filename)
    driver.save_screenshot(path)
    return path

def write_html_report(test_cases):
    html = """
    <html>
    <head>
        <title>Amazon India UI Automation Test Report</title>
        <style>
            body { font-family: Arial, sans-serif; }
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #ddd; padding: 8px; }
            th { background-color: #f2f2f2; }
            .pass { background-color: #c6efce; color: #006100; }
            .fail { background-color: #ffc7ce; color: #9c0006; }
            img { max-width: 200px; max-height: 150px; }
        </style>
    </head>
    <body>
        <h2>Amazon India UI Automation Test Report</h2>
        <table>
            <tr>
                <th>Test Case ID</th>
                <th>Description</th>
                <th>Step</th>
                <th>Status</th>
                <th>Screenshot</th>
            </tr>
    """
    for tc in test_cases:
        for idx, step in enumerate(tc["steps"]):
            status_class = "pass" if tc["status"] == "Pass" else "fail"
            screenshot_tag = ""
            if idx < len(tc["screenshots"]):
                rel_path = os.path.relpath(tc["screenshots"][idx], os.path.dirname(REPORT_FILE))
                screenshot_tag = f'<img src="{rel_path}" alt="screenshot">'
            html += f"""
            <tr>
                <td>{tc['id'] if idx == 0 else ''}</td>
                <td>{tc['description'] if idx == 0 else ''}</td>
                <td>{step}</td>
                <td class="{status_class}">{tc['status']}</td>
                <td>{screenshot_tag}</td>
            </tr>
            """
    html += """
        </table>
    </body>
    </html>
    """
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write(html)

def main():
    options = Options()
    options.add_argument("--start-maximized")
    # Uncomment below for headless execution
    # options.add_argument("--headless")
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 15)
    try:
        driver.get(URL)
        time.sleep(2)
        # TC001: Search for a product
        tc1 = test_cases[0]
        try:
            search_bar = wait.until(EC.presence_of_element_located((By.ID, "twotabsearchtextbox")))
            tc1["screenshots"].append(take_screenshot(driver, "tc001_searchbar"))
            search_bar.clear()
            search_bar.send_keys(SEARCH_TERM)
            tc1["screenshots"].append(take_screenshot(driver, "tc001_entered_search"))
            search_bar.send_keys(Keys.RETURN)
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.s-main-slot")))
            tc1["screenshots"].append(take_screenshot(driver, "tc001_search_results"))
            tc1["status"] = "Pass"
        except Exception as e:
            tc1["screenshots"].append(take_screenshot(driver, "tc001_error"))
            tc1["status"] = "Fail"

        # TC002: Sort by Price: Low to High
        tc2 = test_cases[1]
        try:
            # Try the button dropdown first
            try:
                sort_button = wait.until(EC.element_to_be_clickable((By.ID, "a-autoid-0-announce")))
                sort_button.click()
                tc2["screenshots"].append(take_screenshot(driver, "tc002_sort_dropdown_clicked"))
                price_low_high = wait.until(EC.element_to_be_clickable((By.ID, "s-result-sort-select_1")))
                price_low_high.click()
                tc2["screenshots"].append(take_screenshot(driver, "tc002_sorted"))
            except Exception:
                # Fallback to select element
                select_elem = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "select#s-result-sort-select")))
                select = Select(select_elem)
                select.select_by_value("price-asc-rank")
                tc2["screenshots"].append(take_screenshot(driver, "tc002_sorted_fallback"))
            # Wait for the page to reload sorted results
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.s-main-slot")))
            tc2["status"] = "Pass"
        except Exception as e:
            tc2["screenshots"].append(take_screenshot(driver, "tc002_error"))
            tc2["status"] = "Fail"

        # TC003: Open first product and add to wishlist
        tc3 = test_cases[2]
        try:
            products = wait.until(EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "div.s-main-slot div[data-component-type='s-search-result']")))
            tc3["screenshots"].append(take_screenshot(driver, "tc003_product_list"))
            if not products:
                raise Exception("No products found")
            first_product = products[0]
            title_link = first_product.find_element(By.CSS_SELECTOR, "h2 a, span a.a-link-normal.s-no-outline")
            driver.execute_script("arguments[0].scrollIntoView();", title_link)
            time.sleep(1)
            title_link.click()
            driver.switch_to.window(driver.window_handles[-1])
            wait.until(EC.presence_of_element_located((By.ID, "productTitle")))
            tc3["screenshots"].append(take_screenshot(driver, "tc003_product_page"))
            # Try both wishlist button locators
            try:
                add_to_list_btn = wait.until(EC.element_to_be_clickable((By.ID, "wishListMainButton")))
                add_to_list_btn.click()
                tc3["screenshots"].append(take_screenshot(driver, "tc003_wishlist_clicked"))
            except Exception:
                try:
                    add_to_list_btn = wait.until(EC.element_to_be_clickable((By.ID, "add-to-wishlist-button-submit")))
                    add_to_list_btn.click()
                    tc3["screenshots"].append(take_screenshot(driver, "tc003_wishlist_clicked_fallback"))
                except Exception:
                    tc3["screenshots"].append(take_screenshot(driver, "tc003_wishlist_not_found"))
                    raise Exception("Add to wishlist button not found")
            tc3["status"] = "Pass"
        except Exception as e:
            tc3["screenshots"].append(take_screenshot(driver, "tc003_error"))
            tc3["status"] = "Fail"
    finally:
        driver.quit()
        write_html_report(test_cases)

if __name__ == "__main__":
    main()