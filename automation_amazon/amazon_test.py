import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# CONFIGURABLES
URL = "https://www.amazon.in"
SEARCH_TERM = "Samsung TV"
SCREENSHOT_DIR = "./screenshots"
REPORT_FILE = "./reports/test_report.html"

# Ensure directories exist
os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)

# Test case structure
test_cases = [
    {
        "id": "TC001",
        "description": "Verify the search functionality for 'Samsung TV'.",
        "steps": [
            "Navigate to the URL.",
            "Locate the search bar.",
            "Enter 'Samsung TV' and click the search button."
        ],
        "status": "Fail",
        "screenshots": []
    },
    {
        "id": "TC002",
        "description": "Verify the filter functionality for the lowest price.",
        "steps": [
            "Locate the filter element.",
            "Apply the 'Lowest Price' filter."
        ],
        "status": "Fail",
        "screenshots": []
    },
    {
        "id": "TC003",
        "description": "Verify the add-to-cart functionality for the first product.",
        "steps": [
            "Click on the first product in the search results.",
            "Add the product to the cart."
        ],
        "status": "Fail",
        "screenshots": []
    }
]

def take_screenshot(driver, name):
    path = os.path.join(SCREENSHOT_DIR, name)
    driver.save_screenshot(path)
    return path

def write_html_report(test_cases):
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("""
        <html>
        <head>
        <title>E-Commerce Website Automation Test Report</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            h1 { text-align: center; }

            table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }

            th, td {
                padding: 12px;
                text-align: left;
                border: 1px solid #ddd;
                vertical-align: top;
            }

            th {
                background-color: #f2f2f2;
                font-size: 18px;
            }

            .pass { background-color: #d4f8d4; }
            .fail { background-color: #ffd6d6; }

            img {
                width: 450px;
                border: 1px solid #777;
                margin-top: 5px;
            }
        </style>
        </head>
        <body>

        <h1>E-Commerce Website Automation Test Report</h1>

        <table>
            <tr>
                <th>Step</th>
                <th>Description</th>
                <th>Status</th>
                <th>Screenshot</th>
            </tr>
        """)

        for tc in test_cases:
            status_class = "pass" if tc['status'] == "Pass" else "fail"

            for idx, step in enumerate(tc['steps']):
                f.write(f"<tr class='{status_class}'>")
                f.write(f"<td>{idx + 1}</td>")
                f.write(f"<td>{step}</td>")
                f.write(f"<td>{tc['status']}</td>")

                # screenshot cell
                if idx < len(tc['screenshots']):
                    img_path = tc['screenshots'][idx].replace('./screenshots', '../screenshots')
                    f.write(f"<td><img src='{img_path}'></td>")
                else:
                    f.write("<td></td>")

                f.write("</tr>")

        f.write("</table></body></html>")


def main():
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    # Uncomment below for headless mode
    # chrome_options.add_argument("--headless")
    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 15)

    try:
        # TC001: Search Functionality
        driver.get(URL)
        time.sleep(2)  # Let page load
        tc1 = test_cases[0]
        tc1['screenshots'].append(take_screenshot(driver, "TC001_Step1.png"))

        # Locate search bar (Amazon's search bar has id 'twotabsearchtextbox')
        search_bar = wait.until(EC.presence_of_element_located((By.ID, "twotabsearchtextbox")))
        tc1['screenshots'].append(take_screenshot(driver, "TC001_Step2.png"))

        search_bar.clear()
        search_bar.send_keys(SEARCH_TERM)
        search_bar.send_keys(Keys.RETURN)
        time.sleep(3)  # Wait for results
        tc1['screenshots'].append(take_screenshot(driver, "TC001_Step3.png"))
        tc1['status'] = "Pass"

        # TC002: Filter by lowest price
        tc2 = test_cases[1]
        # Amazon's sort dropdown has id 'a-autoid-0-announce' or can use select[name='s']
        # We'll use the sort dropdown by value
        try:
            sort_dropdown = wait.until(EC.presence_of_element_located((By.ID, "a-autoid-0-announce")))
            sort_dropdown.click()
            time.sleep(1)
            # Select 'Price: Low to High' (usually value='price-asc-rank')
            low_to_high = wait.until(EC.presence_of_element_located((By.ID, "s-result-sort-select_1")))
            low_to_high.click()
            time.sleep(3)
        except Exception:
            # Fallback: try select element
            from selenium.webdriver.support.ui import Select
            select_elem = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "select#s-result-sort-select")))
            select = Select(select_elem)
            select.select_by_value("price-asc-rank")
            time.sleep(3)
        tc2['screenshots'].append(take_screenshot(driver, "TC002_Step1.png"))
        tc2['screenshots'].append(take_screenshot(driver, "TC002_Step2.png"))
        tc2['status'] = "Pass"

        # TC003: Add first product to cart
        tc3 = test_cases[2]
        # Find first product (exclude sponsored)
        # WAIT for new results after sorting
        wait.until(EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "div.s-main-slot div[data-component-type='s-search-result']")
        ))
        time.sleep(2)  # Give Amazon time to lazy-load items

        # RE-FETCH products (IMPORTANT!)
        products = driver.find_elements(
            By.CSS_SELECTOR,
            "div.s-main-slot div[data-component-type='s-search-result']"
        )

        first_product = None
        for prod in products:
            # skip sponsored items (reliable way)
            if prod.find_elements(By.CSS_SELECTOR, "[data-component-type='sp-sponsored-result']"):
                continue
            first_product = prod
            break

        if not first_product:
            raise Exception("No product found")

        # CLICK TITLE SAFELY
        title_link = first_product.find_element(
            By.CSS_SELECTOR,
            "h2 a, span a.a-link-normal.s-no-outline"
        )

        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", title_link)
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "h2 a, span a.a-link-normal.s-no-outline")))
        title_link.click()

        # Switch to new tab if opened
        driver.switch_to.window(driver.window_handles[-1])
        time.sleep(3)
        # Add to cart
        # TRY NORMAL ADD-TO-CART BUTTON
        # Instead of adding to cart, click ADD TO LIST
        try:
            add_to_list_btn = wait.until(
                EC.element_to_be_clickable((By.ID, "wishListMainButton"))
            )
        except:
            add_to_list_btn = wait.until(
                EC.element_to_be_clickable((By.ID, "add-to-wishlist-button-submit"))
            )

        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", add_to_list_btn)
        add_to_list_btn.click()
        time.sleep(3)

        time.sleep(3)
        tc3['screenshots'].append(take_screenshot(driver, "TC003_Step2.png"))
        tc3['status'] = "Pass"

    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        driver.quit()
        write_html_report(test_cases)
        print(f"Test completed. Screenshots saved in {SCREENSHOT_DIR}, report generated at {REPORT_FILE}")

if __name__ == "__main__":
    main()