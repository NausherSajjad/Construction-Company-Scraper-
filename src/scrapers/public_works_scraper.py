# Final code for testing dir scraper independently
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

# def scrape_company(driver, company_name):
#     driver.get(URL)

#     try:
#         # Search input
#         search_box = WebDriverWait(driver, 10).until(
#             EC.presence_of_element_located((By.NAME, "datatable-search"))
#         )
#         search_box.clear()
#         search_box.send_keys(company_name)
#         search_box.send_keys(Keys.RETURN)

#         time.sleep(3)  # wait for results to load

#         # Check if results exist
#         try:
#             company_link = driver.find_element(By.XPATH, "//td[@data-field='legal_name']")
#             company_link.click()
#         except:
#             print(f"No results found for '{company_name}'")
#             return None

#         time.sleep(3)  # wait for details page

#         # Extract fields using only provided IDs
#         phone = safe_get(driver, By.ID, "sp_formfield_business_phone")
#         start_date = safe_get(driver, By.ID, "sp_formfield_registration_start_date")
#         end_date = safe_get(driver, By.ID, "sp_formfield_registration_end_date")
#         ceo = safe_get(driver, By.ID, "sp_formfield_president")
#         email = safe_get(driver, By.ID, "sp_formfield_email")
#         address = safe_get(driver, By.ID, "sp_formfield_address_1")
#         city = safe_get(driver, By.ID, "sp_formfield_city")
#         zip_code = safe_get(driver, By.ID, "sp_formfield_zip")
#         business_type = safe_get(driver, By.ID, "select2-chosen-2")  # Business Type integrated

#         # Calculate years in business
#         years_in_business = "N/A"
#         try:
#             if start_date != "N/A" and end_date != "N/A":
#                 s = datetime.strptime(start_date, "%Y-%m-%d")
#                 e = datetime.strptime(end_date, "%Y-%m-%d")
#                 years_in_business = e.year - s.year
#         except:
#             pass

#         # Show in terminal
#         print("\n--- Company Info ---")
#         print("Company:", company_name)
#         print("Phone:", phone)
#         print("Start Date:", start_date)
#         print("End Date:", end_date)
#         print("Years in Business:", years_in_business)
#         print("Business Type:", business_type)
#         print("CEO:", ceo)
#         print("Email:", email)
#         print("Address:", address)
#         print("City:", city)
#         print("Zip Code:", zip_code)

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
#         print(f"Error scraping '{company_name}': {e}")
#         return None


# def main():
#     df = pd.read_excel(INPUT_FILE)
#     company_names = df["Construction Company Name"].dropna().tolist()

#     results = []
#     driver = webdriver.Chrome()

#     for company in company_names:
#         print(f"\nSearching for: {company}")
#         data = scrape_company(driver, company)
#         if data:
#             results.append(data)

#     driver.quit()

#     if results:
#         pd.DataFrame(results).to_excel(OUTPUT_FILE, index=False)
#         print(f"\n✅ Results saved to {OUTPUT_FILE}")
#     else:
#         print("\n⚠️ No data scraped.")


# if __name__ == "__main__":
#     main()


#Final code with row matching 

import time
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

URL = "https://services.dir.ca.gov/gsp?id=dir_contractors&table=x_cdoi2_csm_portal_customer_account_lookup&view=public&sysparm_fixed_query=type%3D2&filter=contractor_statusINdir_approved,pending,registration_expired"

def safe_get(driver, by, value):
    try:
        el = driver.find_element(by, value)
        return el.get_attribute("value") if el.get_attribute("value") else el.text
    except:
        return ""

def scrape_dir_company(company_name, driver, wait):
    driver.get(URL)
    try:
        search_box = wait.until(EC.presence_of_element_located((By.NAME, "datatable-search")))
        search_box.clear()
        search_box.send_keys(company_name)
        search_box.send_keys(Keys.RETURN)

        time.sleep(3)  # wait for results

        try:
            # Get the first row's legal entity name
            first_row_name_elem = driver.find_element(By.XPATH, "(//td[@data-field='legal_name'])[1]")
            first_row_name = first_row_name_elem.text.strip()

            # Only proceed if the first row matches the input company name
            if first_row_name.lower() != company_name.lower():
                print(f"⚠️ DIR first row '{first_row_name}' does not match '{company_name}'")
                return {}

            # Click the first row
            first_row_name_elem.click()

        except:
            print(f"⚠️ No DIR results for '{company_name}'")
            return {}

        time.sleep(3)

        phone = safe_get(driver, By.ID, "sp_formfield_business_phone")
        start_date = safe_get(driver, By.ID, "sp_formfield_registration_start_date")
        end_date = safe_get(driver, By.ID, "sp_formfield_registration_end_date")
        ceo = safe_get(driver, By.ID, "sp_formfield_president")
        email = safe_get(driver, By.ID, "sp_formfield_email")
        address = safe_get(driver, By.ID, "sp_formfield_address_1")
        city = safe_get(driver, By.ID, "sp_formfield_city")
        zip_code = safe_get(driver, By.ID, "sp_formfield_zip")
        business_type = safe_get(driver, By.ID, "select2-chosen-2")

        years_in_business = ""
        try:
            if start_date and end_date:
                s = datetime.strptime(start_date, "%Y-%m-%d")
                e = datetime.strptime(end_date, "%Y-%m-%d")
                years_in_business = e.year - s.year
        except:
            pass

        return {
            "Phone": phone,
            "Start Date": start_date,
            "End Date": end_date,
            "Years in Business": years_in_business,
            "Business Type": business_type,
            "CEO": ceo,
            "Email": email,
            "Mailing Address": address,
            "City": city,
            "Zip Code": zip_code,
        }

    except Exception as e:
        print(f"❌ DIR error '{company_name}': {e}")
        return {}


