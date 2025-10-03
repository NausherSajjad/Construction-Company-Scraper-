#Final code for testing growjo scraper independently

# import pandas as pd
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.common.exceptions import StaleElementReferenceException, TimeoutException, NoSuchElementException
# from webdriver_manager.chrome import ChromeDriverManager
# import time

# # --- React-safe clear and type function ---
# def clear_and_type_input(driver, element, value):
#     current_value = element.get_attribute("value") or ""
#     for _ in range(len(current_value)):
#         element.send_keys("\b")
#         time.sleep(0.02)
#     for char in value:
#         element.send_keys(char)
#         time.sleep(0.05)
#     element.send_keys(Keys.ENTER)

# def scrape_company(driver, company_name, wait, timeout=8):
#     try:
#         # Locate search box and type company name
#         search_box = wait.until(EC.presence_of_element_located((By.ID, "query-downshift-input")))
#         clear_and_type_input(driver, search_box, company_name)
#         time.sleep(2)  # wait for table to load

#         # Locate table
#         table = wait.until(EC.presence_of_element_located((By.TAG_NAME, "table")))

#         # Take the first valid row with data
#         target_row = None
#         rows = table.find_elements(By.TAG_NAME, "tr")
#         for r in rows:
#             cells = r.find_elements(By.TAG_NAME, "td")
#             if len(cells) > 1 and any(cell.text.strip() for cell in cells):
#                 target_row = r
#                 break

#         if not target_row:
#             print(f"{company_name} → No results found.")
#             return None

#         # Extract headers dynamically
#         headers = []
#         try:
#             header_row = table.find_element(By.TAG_NAME, "thead").find_elements(By.TAG_NAME, "th")
#             for h in header_row:
#                 headers.append(h.text.strip())
#         except NoSuchElementException:
#             headers = [f"Column_{i+1}" for i in range(len(target_row.find_elements(By.TAG_NAME, "td")))]

#         # Extract cell values (ignore last column)
#         cells = target_row.find_elements(By.TAG_NAME, "td")
#         data = {}
#         for i, cell in enumerate(cells[:-1]):  # <-- skip last column
#             header = headers[i] if i < len(headers) else f"Column_{i+1}"
#             data[header] = cell.text.strip()

#         print(f"{company_name} → Extracted all data successfully (last column skipped).")
#         return data

#     except Exception as e:
#         print(f"{company_name} → Error: {e}")
#         return None

# def scrape_growjo(input_file, output_file):
#     df_companies = pd.read_excel(input_file)
#     companies = df_companies["Construction Company Name"].dropna().tolist()

#     driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
#     driver.get("https://growjo.com/")
#     driver.maximize_window()
#     wait = WebDriverWait(driver, 10)

#     results = []
#     for company in companies:
#         data = scrape_company(driver, company, wait)
#         if data:
#             results.append(data)

#     driver.quit()

#     if results:
#         df_results = pd.DataFrame(results)
#         df_results.to_excel(output_file, index=False)
#         print(f"\n✅ Scraping Completed. Results saved in {output_file}")
#     else:
#         print("\nNo valid data found for any company.")

# if __name__ == "__main__":
#     input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/5 Construction Company Test List (2) (1) (2).xlsx"
#     output_file = "growjo_output.xlsx"
#     scrape_growjo(input_file, output_file)


# Final integration code

import time
import re
import logging
from logging.handlers import RotatingFileHandler
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

GROWJO_URL = "https://growjo.com/"

# -----------------------------
# Logging setup
# -----------------------------
logger = logging.getLogger("Growjo")
logger.setLevel(logging.INFO)
handler = RotatingFileHandler("scraper.log", maxBytes=2_000_000, backupCount=5)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(source)s - %(company)s - %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

# -----------------------------
# Name normalization
# -----------------------------
def normalize_name(name: str) -> str:
    if not name:
        return ""
    name = name.lower().strip()
    name = name.replace("&", "and")
    name = re.sub(r"[^a-z0-9\s]", "", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip()

# -----------------------------
# Helper: clear and type input
# -----------------------------
def clear_and_type_input(driver, element, value):
    current_value = element.get_attribute("value") or ""
    for _ in range(len(current_value)):
        element.send_keys("\b")
        time.sleep(0.02)
    for char in value:
        element.send_keys(char)
        time.sleep(0.05)
    element.send_keys(Keys.ENTER)

# -----------------------------
# Growjo Scraper
# -----------------------------
def scrape_growjo_company(company_name, driver, wait, timeout=8):
    try:
        driver.get(GROWJO_URL)
        time.sleep(2)

        # Enter company name
        search_box = wait.until(lambda d: d.find_element(By.ID, "query-downshift-input"))
        clear_and_type_input(driver, search_box, company_name)
        time.sleep(2)

        # Wait for table
        table = wait.until(lambda d: d.find_element(By.TAG_NAME, "table"))
        rows = table.find_elements(By.TAG_NAME, "tr")
        target_row = None

        # Find exact matching row
        for r in rows:
            cells = r.find_elements(By.TAG_NAME, "td")
            if len(cells) < 2:
                continue
            company_cell = cells[1]
            a_tags = company_cell.find_elements(By.TAG_NAME, "a")
            if not a_tags:
                continue
            extracted_name = a_tags[-1].text.strip()
            if normalize_name(extracted_name) == normalize_name(company_name):
                target_row = r
                break
            else:
                print(f"⚠️ Growjo mismatch → Input: '{company_name}', Found: '{extracted_name}'")

        if not target_row:
            msg = "No matching row found"
            print(f"⚠️ Growjo → {msg} for {company_name}")
            logger.warning(msg, extra={'source': 'Growjo', 'company': company_name})
            return {}

        # Extract headers dynamically
        headers = []
        try:
            header_row = table.find_element(By.TAG_NAME, "thead").find_elements(By.TAG_NAME, "th")
            headers = [h.text.strip() for h in header_row]
        except:
            headers = [f"Column_{i+1}" for i in range(len(target_row.find_elements(By.TAG_NAME, "td")))]

        # Extract data (skip last column = button)
        data = {}
        cells = target_row.find_elements(By.TAG_NAME, "td")
        for i, cell in enumerate(cells[:-1]):
            header = headers[i] if i < len(headers) else f"Column_{i+1}"
            data[header] = cell.text.strip() if cell.text.strip() else ""

        print(f"✅ Growjo scraping done for: {company_name}")
        return data

    except Exception as e:
        msg = f"Error scraping Growjo for {company_name}"
        print(f"❌ {msg}")
        logger.error(msg, extra={'source': 'Growjo', 'company': company_name})
        return {}
