# # Final code for testing dir scraper independently
# import time
# import pandas as pd
# from datetime import datetime
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC

# # Input/Output files
# INPUT_FILE = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/companies.xlsx"
# OUTPUT_FILE = "dir_results.xlsx"

# URL = "https://services.dir.ca.gov/gsp?id=dir_contractors&table=x_cdoi2_csm_portal_customer_account_lookup&view=public&sysparm_fixed_query=type%3D2&filter=contractor_statusINdir_approved,pending,registration_expired"

# def safe_get(driver, by, value):
#     """Return element value or 'N/A' if not found"""
#     try:
#         el = driver.find_element(by, value)
#         return el.get_attribute("value") if el.get_attribute("value") else el.text
#     except:
#         return "N/A"

# def scrape_company(driver, wait, company_name):
#     driver.get(URL)
#     try:
#         # Search input
#         search_box = wait.until(
#             EC.presence_of_element_located((By.NAME, "datatable-search"))
#         )
#         search_box.clear()
#         search_box.send_keys(company_name)
#         search_box.send_keys(Keys.RETURN)

#         time.sleep(3)  # allow results to load

#         # Check if results exist
#         try:
#             first_row_elem = driver.find_element(By.XPATH, "(//td[@data-field='legal_name'])[1]")
#             first_row_name = first_row_elem.text.strip()

#             if first_row_name.lower() != company_name.lower():
#                 print(f"⚠️ DIR first row '{first_row_name}' does not match '{company_name}'")
#                 return None

#             first_row_elem.click()
#         except:
#             print(f"⚠️ No DIR results for '{company_name}'")
#             return None

#         time.sleep(3)  # wait for details page

#         # Extract fields
#         phone = safe_get(driver, By.ID, "sp_formfield_business_phone")
#         start_date = safe_get(driver, By.ID, "sp_formfield_registration_start_date")
#         end_date = safe_get(driver, By.ID, "sp_formfield_registration_end_date")
#         ceo = safe_get(driver, By.ID, "sp_formfield_president")
#         email = safe_get(driver, By.ID, "sp_formfield_email")
#         address = safe_get(driver, By.ID, "sp_formfield_address_1")
#         city = safe_get(driver, By.ID, "sp_formfield_city")
#         zip_code = safe_get(driver, By.ID, "sp_formfield_zip")
#         business_type = safe_get(driver, By.ID, "select2-chosen-2")

#         # Calculate years in business
#         years_in_business = "N/A"
#         try:
#             if start_date != "N/A" and end_date != "N/A":
#                 s = datetime.strptime(start_date, "%Y-%m-%d")
#                 e = datetime.strptime(end_date, "%Y-%m-%d")
#                 years_in_business = e.year - s.year
#         except:
#             pass

#         print(f"✅ DIR scraping completed for: {company_name}")

#         return {
#             "Company": company_name,
#             "Phone": phone,
#             "Start Date": start_date,
#             "End Date": end_date,
#             "Years in Business": years_in_business,
#             "Business Type": business_type,
#             "CEO": ceo,
#             "Email": email,
#             "Address": address,
#             "City": city,
#             "Zip Code": zip_code,
#         }

#     except Exception as e:
#         print(f"❌ DIR error '{company_name}': {e}")
#         return None


# def main():
#     df = pd.read_excel(INPUT_FILE)
#     company_names = df["Construction Company Name"].dropna().tolist()

#     results = []
#     driver = webdriver.Chrome()
#     wait = WebDriverWait(driver, 10)

#     for company in company_names:
#         print(f"\n🔎 Scraping DIR for: {company}")
#         data = scrape_company(driver, wait, company)
#         if data:
#             results.append(data)

#     driver.quit()

#     if results:
#         pd.DataFrame(results).to_excel(OUTPUT_FILE, index=False)
#         print(f"\n✅ Results saved to {OUTPUT_FILE}")
#     else:
#         print("\n⚠️ No DIR data scraped.")


# if __name__ == "__main__":
#     main()


# Final code

import time
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

# -----------------------------
# Setup Rotating Logger
# -----------------------------
logger = logging.getLogger("DIR_Scraper")
logger.setLevel(logging.INFO)
handler = RotatingFileHandler("dir_scraper.log", maxBytes=5*1024*1024, backupCount=3)
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

# -----------------------------
# Helper function to safely get text/value
# -----------------------------
def safe_get(driver, by, value):
    try:
        el = driver.find_element(by, value)
        return el.get_attribute("value") if el.get_attribute("value") else el.text
    except:
        return ""

# -----------------------------
# Normalize company names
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
# DIR scraper
# -----------------------------
URL = "https://services.dir.ca.gov/gsp?id=dir_contractors&table=x_cdoi2_csm_portal_customer_account_lookup&view=public&sysparm_fixed_query=type%3D2&filter=contractor_statusINdir_approved,pending,registration_expired"

def scrape_dir_company(company_name, driver, wait):
    try:
        print(f"\n🔎 Scraping DIR: {company_name}")
        logger.info(f"[DIR] Start scraping | Company: {company_name} | URL: {URL}")

        driver.get(URL)
        try:
            search_box = wait.until(EC.presence_of_element_located((By.NAME, "datatable-search")))
            search_box.clear()
            search_box.send_keys(company_name)
            search_box.send_keys(Keys.RETURN)
        except Exception as e:
            msg = f"Search box not found or failed input"
            print(f"⚠️ {msg}")
            logger.warning(f"[DIR][Parse Error] {msg} | Company: {company_name}")
            return {}

        time.sleep(3)  # wait for results to load

        rows = driver.find_elements(By.XPATH, "//tbody/tr")
        if not rows:
            msg = "No results found"
            print(f"⚠️ {msg}")
            logger.info(f"[DIR] {msg} | Company: {company_name}")
            return {}

        normalized_input = normalize_name(company_name)
        matched_row = None

        # Check all rows against Legal Name and DBA
        for row in rows:
            try:
                legal_name_elem = row.find_element(By.XPATH, ".//td[@data-field='legal_name']")
                dba_name_elem = row.find_element(By.XPATH, ".//td[@data-field='doing_business_as']")

                legal_name = legal_name_elem.text.strip()
                dba_name = dba_name_elem.text.strip()

                if (normalized_input == normalize_name(legal_name) or
                    normalized_input == normalize_name(dba_name)):
                    matched_row = legal_name_elem  # Click on legal_name cell
                    break
            except:
                continue

        if not matched_row:
            msg = "No matching row found for normalized company name or DBA"
            print(f"⚠️ {msg}")
            logger.warning(f"[DIR] {msg} | Company: {company_name}")
            return {}

        # Click matched row to open details
        matched_row.click()
        time.sleep(3)

        # Extract fields safely
        phone = safe_get(driver, By.ID, "sp_formfield_business_phone")
        start_date = safe_get(driver, By.ID, "sp_formfield_registration_start_date")
        end_date = safe_get(driver, By.ID, "sp_formfield_registration_end_date")
        ceo = safe_get(driver, By.ID, "sp_formfield_president")
        email = safe_get(driver, By.ID, "sp_formfield_email")
        address = safe_get(driver, By.ID, "sp_formfield_address_1")
        city = safe_get(driver, By.ID, "sp_formfield_city")
        zip_code = safe_get(driver, By.ID, "sp_formfield_zip")
        business_type = safe_get(driver, By.ID, "select2-chosen-2")

        # Extract website from email (skip free providers)
        website = ""
        if email and "@" in email:
            domain = email.split("@")[-1].lower()
            free_providers = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com", "icloud.com"}
            if domain not in free_providers:
                website = domain

        # Set Years in Business based on start date
        years_in_business = ""
        try:
            if start_date:
                s = datetime.strptime(start_date, "%Y-%m-%d")
                years_in_business = f"Since {s.year}"
        except:
            pass

        data = {
            "Phone": phone,
            "Start Date": start_date,
            "End Date": end_date,
            "Years in Business": years_in_business,
            "Business Type": business_type,
            "CEO": ceo,
            "Email": email,
            "Website": website,
            "Mailing Address": address,
            "City": city,
            "Zip Code": zip_code,
        }

        print(f"✅ DIR scraping completed for: {company_name}")
        logger.info(f"[DIR][Success] Scraping completed | Company: {company_name}")
        return data

    except Exception as e:
        msg = f"Error scraping DIR {company_name}"
        print(f"❌ {msg}")
        logger.error(f"[DIR][Network/Parse Error] {msg} | Company: {company_name}")
        return {}
