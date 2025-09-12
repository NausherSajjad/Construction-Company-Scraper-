# Final optimized code to test scraper independently

# import re
# import pandas as pd
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.chrome.service import Service
# from selenium.common.exceptions import NoSuchElementException, TimeoutException
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from webdriver_manager.chrome import ChromeDriverManager

# def scrape_buildzoom(input_file, output_file):
#     # Read only required columns from CSLB output
#     df = pd.read_excel(input_file)
#     if 'Construction Company Name' not in df.columns:
#         raise ValueError("Column 'Construction Company Name' not found in Excel file")

#     results = []

#     driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
#     driver.maximize_window()
#     wait = WebDriverWait(driver, 10)

#     for idx, row in df.iterrows():
#         company_name = str(row.get('Construction Company Name', '')).strip()
#         if not company_name:
#             print(f"⚠️ Row {idx} has empty company name — skipping.")
#             continue

#         city_from_cslb = row.get('City', '')
#         search_city = str(city_from_cslb).strip() if pd.notna(city_from_cslb) and city_from_cslb.strip() else "USA"
#         print(f"\n🔎 Scraping: {company_name} ({search_city})")

#         try:
#             driver.get("https://www.buildzoom.com/")

#             # Browse Contractors tab
#             try:
#                 browse_tab = wait.until(
#                     EC.element_to_be_clickable((By.XPATH, "//div[@class='search-tab-text' and text()='Browse Contractors']"))
#                 )
#                 browse_tab.click()
#             except TimeoutException:
#                 print(f"⚠️ Browse tab not found for {company_name}, skipping...")
#                 continue

#             # Enter company name
#             search_box = wait.until(EC.presence_of_element_located((By.ID, "txt_search_key")))
#             search_box.clear()
#             search_box.send_keys(company_name)

#             # Enter city (if box exists)
#             try:
#                 city_box = driver.find_element(By.ID, "location")
#                 city_box.clear()
#                 city_box.send_keys(search_city)
#             except NoSuchElementException:
#                 pass

#             # Handle dropdown
#             try:
#                 dropdown_company = wait.until(
#                     EC.presence_of_element_located((By.XPATH, "//ul[contains(@class,'dropdown-menu')]//li[1]/a/span/strong"))
#                 )
#                 if dropdown_company.text.strip().upper() != company_name.upper():
#                     print(f"⚠️ Company mismatch for {company_name}, skipping...")
#                     continue
#                 dropdown_company.click()
#             except TimeoutException:
#                 print(f"⚠️ Company dropdown not found for {company_name}, skipping...")
#                 continue

#             # Search button
#             try:
#                 search_button = driver.find_element(By.XPATH, "//button[@type='submit' and contains(text(),'Search')]")
#                 search_button.click()
#             except NoSuchElementException:
#                 pass

#             # Get profile link
#             try:
#                 profile_link_elem = wait.until(
#                     EC.presence_of_element_located((By.XPATH, "//div[@class='contractor-details-header']/a[contains(@href,'/contractor/')]"))
#                 )
#                 profile_link = profile_link_elem.get_attribute("href")
#             except TimeoutException:
#                 print(f"⚠️ No contractor profile found for {company_name}")
#                 continue

#             driver.get(profile_link)

#             # Initialize data dict
#             data = row.to_dict()
#             data['BuildZoom Profile'] = profile_link

#             # Phone
#             try:
#                 phone_elem = driver.find_element(By.XPATH, "//span[@class='phone']//a")
#                 phone_text = phone_elem.text.strip()
#                 if phone_text:
#                     data['Phone'] = phone_text
#             except NoSuchElementException:
#                 pass

#             # Address
#             try:
#                 addr_elem = driver.find_element(By.XPATH, "//div[@class='street-address']")
#                 address_text = addr_elem.text.strip()
#                 if address_text:
#                     data['Mailing Address'] = address_text
#                     city_match = re.search(r",\s*([A-Za-z ]+)", address_text)
#                     data['City'] = city_match.group(1).strip() if city_match else ''
#                     zip_match = re.search(r"\b\d{5}(?:-\d{4})?\b", address_text)
#                     data['Zip Code'] = zip_match.group(0) if zip_match else ''
#             except NoSuchElementException:
#                 data['Mailing Address'] = data.get('Mailing Address', '')
#                 data['City'] = data.get('City', '')
#                 data['Zip Code'] = data.get('Zip Code', '')

#             # License table
#             try:
#                 table_rows = driver.find_elements(By.XPATH, "//table[@class='bz-info-table']/tbody/tr")
#                 for row_table in table_rows:
#                     tds = row_table.find_elements(By.TAG_NAME, 'td')
#                     if len(tds) < 2:
#                         continue
#                     label = tds[0].text.strip()
#                     value = tds[1].text.strip()
#                     if label == 'License #':
#                         data['License Numbers'] = value
#                     elif label == 'Status':
#                         data['License Types'] = value
#                     elif label == 'Type':
#                         data['License Type'] = value
#                     elif label == 'Business Type':
#                         data['Business Type'] = value
#             except NoSuchElementException:
#                 pass

#             # EMPLOYEE SECTION 
#             data['President'] = ''
#             data['Officers'] = []
#             data['Other Employees'] = []

#             role_map = {
#                 "president": "President",
#                 "ceo": "President",
#                 "sole owner": "President",
#                 "rmo": "RMO",
#                 "rme": "RME",
#                 "cfo": "CFO",
#                 "owner": "Owner",
#                 "officer": "Officers"
#             }

#             try:
#                 employee_blocks = driver.find_elements(By.XPATH, "//div[@class='employee-description']")
#                 for emp in employee_blocks:
#                     try:
#                         name = emp.find_element(By.CLASS_NAME, "main-description").text.strip()
#                         role_text = emp.find_element(By.CLASS_NAME, "sub-description").text.strip().lower()
#                         roles = [r.strip() for r in role_text.replace("pres", "president").split("/")]
                        
#                         mapped_any = False
#                         for role in roles:
#                             for key, col in role_map.items():
#                                 if key in role:
#                                     if col == "Officers":
#                                         data['Officers'].append(name)
#                                     else:
#                                         data[col] = name
#                                     mapped_any = True
#                                     break
#                         if not mapped_any:
#                             data["Other Employees"].append(f"{name} ({role_text})")
#                     except Exception:
#                         continue

#                 # Convert lists to strings
#                 data['Officers'] = ", ".join(data['Officers'])
#                 data['Other Employees'] = ", ".join(data['Other Employees'])

#             except Exception:
#                 data['Officers'] = ''
#                 data['Other Employees'] = ''

#             results.append(data)
#             print(f"[SUCCESS] {company_name}")

#         except Exception as e:
#             print(f"[ERROR] {company_name}: {e}")
#             continue

#     driver.quit()

#     results_df = pd.DataFrame(results)

#     # Drop fully empty columns-
#     results_df = results_df.dropna(axis=1, how="all")

#     results_df.to_excel(output_file, index=False)
#     print(f"\n✅ BuildZoom scraping complete. Results saved to {output_file}")


# if __name__ == "__main__":
#     input_file = "cslb_output.xlsx"
#     output_file = "buildzoom_output.xlsx"
#     scrape_buildzoom(input_file, output_file)



# # Final code with  compant link comparison with input company name 

import re
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException

def scrape_buildzoom(company_name, driver, wait):
    try:
        print(f"\n🔎 Scraping: {company_name}")
        driver.get("https://www.buildzoom.com/")

        # Browse Contractors tab
        try:
            browse_tab = wait.until(
                lambda d: d.find_element(By.XPATH, "//div[@class='search-tab-text' and text()='Browse Contractors']")
            )
            browse_tab.click()
        except TimeoutException:
            print(f"⚠️ Browse tab not found for {company_name}, skipping...")
            return {}

        # Enter company name
        search_box = wait.until(lambda d: d.find_element(By.ID, "txt_search_key"))
        search_box.clear()
        search_box.send_keys(company_name)

        # Handle dropdown 
        try:
            dropdown_company = wait.until(
                lambda d: d.find_element(By.XPATH, "//ul[contains(@class,'dropdown-menu')]//li[1]/a/span/strong")
            )
            dropdown_company.click()
        except TimeoutException:
            print(f"⚠️ Company dropdown not found for {company_name}, skipping...")
            return {}

        # Search button click 
        try:
            search_button = driver.find_element(By.XPATH, "//button[@type='submit' and contains(text(),'Search')]")
            search_button.click()
        except NoSuchElementException:
            pass

        # Check all links on the search results page for exact match
        try:
            result_links = wait.until(
                lambda d: d.find_elements(By.XPATH, "//div[@class='contractor-details-header']/a[contains(@href,'/contractor/')]")
            )
            profile_link = None
            for link_elem in result_links:
                link_text = link_elem.text.strip()
                if link_text.upper() == company_name.upper():  # exact match check
                    profile_link = link_elem.get_attribute("href")
                    break

            if not profile_link:
                print(f"⚠️ No exact company match found for {company_name}")
                return {}

        except TimeoutException:
            print(f"⚠️ No contractor profile found for {company_name}")
            return {}

        driver.get(profile_link)

        data = {"BuildZoom Profile": profile_link}

        # Phone
        try:
            phone_elem = driver.find_element(By.XPATH, "//span[@class='phone']//a")
            phone_text = phone_elem.text.strip()
            if phone_text:
                data['Phone'] = phone_text
        except NoSuchElementException:
            data['Phone'] = ''

        # Address
        try:
            addr_elem = driver.find_element(By.XPATH, "//div[@class='street-address']")
            address_text = addr_elem.text.strip()
            if address_text:
                data['Mailing Address'] = address_text
                city_match = re.search(r",\s*([A-Za-z ]+)", address_text)
                data['City'] = city_match.group(1).strip() if city_match else ''
                # ✅ Modified zip code extraction: take the last 5-digit number in the address
                zip_matches = re.findall(r"\b\d{5}(?:-\d{4})?\b", address_text)
                data['Zip Code'] = zip_matches[-1] if zip_matches else ''
        except NoSuchElementException:
            data['Mailing Address'] = data.get('Mailing Address', '')
            data['City'] = data.get('City', '')
            data['Zip Code'] = data.get('Zip Code', '')

        # License table
        try:
            table_rows = driver.find_elements(By.XPATH, "//table[@class='bz-info-table']/tbody/tr")
            for row_table in table_rows:
                tds = row_table.find_elements(By.TAG_NAME, 'td')
                if len(tds) < 2:
                    continue
                label = tds[0].text.strip()
                value = tds[1].text.strip()
                if label == 'License #':
                    data['License Numbers'] = value
                elif label == 'Status':
                    data['License Types'] = value
                elif label == 'Type':
                    data['License Type'] = value
                elif label == 'Business Type':
                    data['Business Type'] = value
        except NoSuchElementException:
            pass

        # Employee Section
        data['President'] = ''
        data['Officers'] = []
        data['Other Employees'] = []

        role_map = {
            "president": "President",
            "ceo": "President",
            "sole owner": "President",
            "rmo": "RMO",
            "rme": "RME",
            "cfo": "CFO",
            "owner": "Owner",
            "officer": "Officers"
        }

        try:
            employee_blocks = driver.find_elements(By.XPATH, "//div[@class='employee-description']")
            for emp in employee_blocks:
                try:
                    name = emp.find_element(By.CLASS_NAME, "main-description").text.strip()
                    role_text = emp.find_element(By.CLASS_NAME, "sub-description").text.strip().lower()
                    roles = [r.strip() for r in role_text.replace("pres", "president").split("/")]
                    mapped_any = False
                    for role in roles:
                        for key, col in role_map.items():
                            if key in role:
                                if col == "Officers":
                                    data['Officers'].append(name)
                                else:
                                    data[col] = name
                                mapped_any = True
                                break
                    if not mapped_any:
                        data["Other Employees"].append(f"{name} ({role_text})")
                except Exception:
                    continue

            data['Officers'] = ", ".join(data['Officers'])
            data['Other Employees'] = ", ".join(data['Other Employees'])

        except Exception:
            data['Officers'] = ''
            data['Other Employees'] = ''

        print(f"[SUCCESS] {company_name}")
        return data

    except Exception as e:
        print(f"[ERROR] {company_name}: {e}")
        return {}
