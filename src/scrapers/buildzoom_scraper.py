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

# def scrape_buildzoom_company(company_name, driver, wait):
#     try:
#         print(f"\n🔎 Scraping: {company_name}")
#         driver.get("https://www.buildzoom.com/")

#         # Browse Contractors tab
#         try:
#             browse_tab = wait.until(
#                 lambda d: d.find_element(By.XPATH, "//div[@class='search-tab-text' and text()='Browse Contractors']")
#             )
#             browse_tab.click()
#         except TimeoutException:
#             print(f"⚠️ Browse tab not found for {company_name}, skipping...")
#             return {}

#         # Enter company name
#         search_box = wait.until(lambda d: d.find_element(By.ID, "txt_search_key"))
#         search_box.clear()
#         search_box.send_keys(company_name)

#         # Handle dropdown - wait for <a> inside first <li>
#         try:
#             first_link = wait.until(
#                 lambda d: d.find_element(By.XPATH, "//ul[contains(@class,'dropdown-menu')]/li[1]/a")
#             )

#             # Extract company name
#             try:
#                 span_elem = first_link.find_element(By.TAG_NAME, "span")
#                 try:
#                     dropdown_company_name = span_elem.find_element(By.TAG_NAME, "strong").text.strip()
#                 except NoSuchElementException:
#                     dropdown_company_name = span_elem.text.strip()
#             except NoSuchElementException:
#                 dropdown_company_name = first_link.text.strip()  # fallback

#             # Compare with input company name
#             if dropdown_company_name.lower() != company_name.lower():
#                 print(f"⚠️ First dropdown company does not match. Found: {dropdown_company_name}")
#                 return {}

#             first_link.click()

#         except TimeoutException:
#             print(f"⚠️ Dropdown first company not found for {company_name}")
#             return {}
#         except NoSuchElementException:
#             print(f"⚠️ First company <a> or <span> not found for {company_name}")
#             return {}

#         # Search button click (optional)
#         try:
#             search_button = driver.find_element(By.XPATH, "//button[@type='submit' and contains(text(),'Search')]")
#             search_button.click()
#         except NoSuchElementException:
#             pass

#         # Check search results for exact match
#         try:
#             result_links = wait.until(
#                 lambda d: d.find_elements(By.XPATH, "//div[@class='contractor-details-header']/a[contains(@href,'/contractor/')]")
#             )
#             profile_link = None
#             for link_elem in result_links:
#                 if link_elem.text.strip().upper() == company_name.upper():
#                     profile_link = link_elem.get_attribute("href")
#                     break

#             if not profile_link:
#                 print(f"⚠️ No exact company match found for {company_name}")
#                 return {}

#         except TimeoutException:
#             print(f"⚠️ No contractor profile found for {company_name}")
#             return {}

#         driver.get(profile_link)

#         data = {"Construction Company Name": company_name, "BuildZoom Profile": profile_link}

#         # Phone
#         try:
#             phone_elem = driver.find_element(By.XPATH, "//span[@class='phone']//a")
#             phone_text = phone_elem.text.strip()
#             if phone_text:
#                 data['Phone'] = phone_text
#         except NoSuchElementException:
#             data['Phone'] = ''

#         # Address
#         try:
#             addr_elem = driver.find_element(By.XPATH, "//div[@class='street-address']")
#             address_text = addr_elem.text.strip()
#             if address_text:
#                 data['Mailing Address'] = address_text
#                 city_match = re.search(r",\s*([A-Za-z ]+)", address_text)
#                 data['City'] = city_match.group(1).strip() if city_match else ''
#                 zip_matches = re.findall(r"\b\d{5}(?:-\d{4})?\b", address_text)
#                 data['Zip Code'] = zip_matches[-1] if zip_matches else ''
#         except NoSuchElementException:
#             data['Mailing Address'] = ''
#             data['City'] = ''
#             data['Zip Code'] = ''

#         # License table
#         try:
#             table_rows = driver.find_elements(By.XPATH, "//table[@class='bz-info-table']/tbody/tr")
#             for row_table in table_rows:
#                 tds = row_table.find_elements(By.TAG_NAME, 'td')
#                 if len(tds) < 2:
#                     continue
#                 label = tds[0].text.strip()
#                 value = tds[1].text.strip()
#                 if label == 'License #':
#                     data['License Numbers'] = value
#                 elif label == 'Status':
#                     data['License Types'] = value
#                 elif label == 'Type':
#                     data['License Type'] = value
#                 elif label == 'Business Type':
#                     data['Business Type'] = value
#         except NoSuchElementException:
#             pass

#         # Employee Section
#         data['President'] = ''
#         data['Officers'] = []
#         data['Other Employees'] = []

#         role_map = {
#             "president": "President",
#             "ceo": "President",
#             "sole owner": "President",
#             "rmo": "RMO",
#             "rme": "RME",
#             "cfo": "CFO",
#             "owner": "Owner",
#             "officer": "Officers"
#         }

#         try:
#             employee_blocks = driver.find_elements(By.XPATH, "//div[@class='employee-description']")
#             for emp in employee_blocks:
#                 try:
#                     name = emp.find_element(By.CLASS_NAME, "main-description").text.strip()
#                     role_text = emp.find_element(By.CLASS_NAME, "sub-description").text.strip().lower()
#                     roles = [r.strip() for r in role_text.replace("pres", "president").split("/")]
#                     mapped_any = False
#                     for role in roles:
#                         for key, col in role_map.items():
#                             if key in role:
#                                 if col == "Officers":
#                                     data['Officers'].append(name)
#                                 else:
#                                     data[col] = name
#                                 mapped_any = True
#                                 break
#                     if not mapped_any:
#                         data["Other Employees"].append(f"{name} ({role_text})")
#                 except Exception:
#                     continue

#             data['Officers'] = ", ".join(data['Officers'])
#             data['Other Employees'] = ", ".join(data['Other Employees'])
#         except Exception:
#             data['Officers'] = ''
#             data['Other Employees'] = ''

#         print(f"[SUCCESS] {company_name}")
#         return data

#     except Exception as e:
#         print(f"[ERROR] {company_name}: {e}")
#         return {}

# def scrape_buildzoom_client(input_file, output_file):
#     df = pd.read_excel(input_file)
#     if 'Construction Company Name' not in df.columns:
#         raise ValueError("Column 'Construction Company Name' not found in Excel file")

#     results = []

#     chrome_options = webdriver.ChromeOptions()
#     chrome_options.add_argument("--disable-gpu")  # disable GPU to avoid errors
#     driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
#     driver.maximize_window()
#     wait = WebDriverWait(driver, 10)

#     for idx, row in df.iterrows():
#         company_name = str(row.get('Construction Company Name', '')).strip()
#         if not company_name:
#             print(f"⚠️ Row {idx} has empty company name — skipping.")
#             continue
#         data = scrape_buildzoom_company(company_name, driver, wait)
#         if data:
#             results.append(data)

#     driver.quit()

#     results_df = pd.DataFrame(results)
#     results_df = results_df.dropna(axis=1, how="all")
#     results_df.to_excel(output_file, index=False)
#     print(f"\n✅ BuildZoom scraping complete. Results saved to {output_file}")

# if __name__ == "__main__":
#     input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/client_file.xlsx"  # client-provided file with company names
#     output_file = "buildzoom_output.xlsx"
#     scrape_buildzoom_client(input_file, output_file)

# # Full updated code with logging and name normalization mailing address include zip code city

# import re
# from selenium.webdriver.common.by import By
# from selenium.common.exceptions import NoSuchElementException, TimeoutException
# import logging
# from logging.handlers import RotatingFileHandler

# # -----------------------------
# # Logging setup
# # -----------------------------
# logger = logging.getLogger("BuildZoom")
# logger.setLevel(logging.INFO)
# handler = RotatingFileHandler("scraper.log", maxBytes=2_000_000, backupCount=5)
# formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(source)s - %(company)s - %(message)s")
# handler.setFormatter(formatter)
# logger.addHandler(handler)

# # -----------------------------
# # Name normalization (keep suffix)
# # -----------------------------
# def normalize_name_keep_suffix(name: str) -> str:
#     """
#     Normalize company name for matching while preserving suffixes like Inc, LLC, Corp.
#     """
#     if not name:
#         return ""
#     name = name.strip().lower()
#     name = name.replace("&", "and")
#     # Remove only non-alphanumeric characters except spaces and dots (to keep "Inc." etc.)
#     name = re.sub(r"[^a-z0-9\s\.]", "", name)
#     # Normalize spaces
#     name = re.sub(r"\s+", " ", name)
#     return name.strip()

# # -----------------------------
# # BuildZoom Scraper
# # -----------------------------
# def scrape_buildzoom(company_name, driver, wait):
#     try:
#         print(f"\n🔎 Scraping: {company_name}")
#         driver.get("https://www.buildzoom.com/")

#         # Browse Contractors tab
#         try:
#             browse_tab = wait.until(
#                 lambda d: d.find_element(By.XPATH, "//div[@class='search-tab-text' and text()='Browse Contractors']")
#             )
#             browse_tab.click()
#         except TimeoutException:
#             msg = "Browse Contractors tab not found"
#             print(f"⚠️ {msg}")
#             logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#             return {}
        
#         # Enter company name
#         search_box = wait.until(lambda d: d.find_element(By.ID, "txt_search_key"))
#         search_box.clear()
#         search_box.send_keys(company_name)

#         # Handle dropdown - first <li>/<a>
#         try:
#             first_link = wait.until(
#                 lambda d: d.find_element(By.XPATH, "//ul[contains(@class,'dropdown-menu')]/li[1]/a")
#             )
#             try:
#                 span_elem = first_link.find_element(By.TAG_NAME, "span")
#                 try:
#                     dropdown_company_name = span_elem.find_element(By.TAG_NAME, "strong").text.strip()
#                 except NoSuchElementException:
#                     dropdown_company_name = span_elem.text.strip()
#             except NoSuchElementException:
#                 dropdown_company_name = first_link.text.strip()

#             if normalize_name_keep_suffix(dropdown_company_name) != normalize_name_keep_suffix(company_name):
#                 msg = f"First dropdown company mismatch -> found '{dropdown_company_name}'"
#                 print(f"⚠️ {msg}")
#                 logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#                 return {}

#             first_link.click()
#         except (TimeoutException, NoSuchElementException):
#             msg = "Dropdown first company not found"
#             print(f"⚠️ {msg}")
#             logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#             return {}

#         # Optional search button
#         try:
#             search_button = driver.find_element(By.XPATH, "//button[@type='submit' and contains(text(),'Search')]")
#             search_button.click()
#         except NoSuchElementException:
#             pass

#         # Check search results for exact match
#         try:
#             result_links = wait.until(
#                 lambda d: d.find_elements(By.XPATH, "//div[@class='contractor-details-header']/a[contains(@href,'/contractor/')]")
#             )
#             profile_link = None
#             for link_elem in result_links:
#                 if normalize_name_keep_suffix(link_elem.text.strip()) == normalize_name_keep_suffix(company_name):
#                     profile_link = link_elem.get_attribute("href")
#                     break
#             if not profile_link:
#                 msg = "No exact company match found"
#                 print(f"⚠️ {msg}")
#                 logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#                 return {}
#         except TimeoutException:
#             msg = "No contractor profile found"
#             print(f"⚠️ {msg}")
#             logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#             return {}

#         driver.get(profile_link)
#         data = {"BuildZoom Profile": profile_link}

#         # Phone
#         try:
#             phone_elem = driver.find_element(By.XPATH, "//span[@class='phone']//a")
#             data['Phone'] = phone_elem.text.strip() if phone_elem.text.strip() else ''
#         except NoSuchElementException:
#             data['Phone'] = ''

#         # Address
#         try:
#             addr_elem = driver.find_element(By.XPATH, "//div[@class='street-address']")
#             address_text = addr_elem.text.strip()
#             if address_text:
#                 data['Mailing Address'] = address_text
#                 city_match = re.search(r",\s*([A-Za-z ]+)", address_text)
#                 data['City'] = city_match.group(1).strip() if city_match else ''
#                 zip_matches = re.findall(r"\b\d{5}(?:-\d{4})?\b", address_text)
#                 data['Zip Code'] = zip_matches[-1] if zip_matches else ''
#         except NoSuchElementException:
#             data['Mailing Address'] = data.get('Mailing Address', '')
#             data['City'] = data.get('City', '')
#             data['Zip Code'] = data.get('Zip Code', '')

#         # -----------------------------
#         # License table (multiple licenses)
#         # -----------------------------
#         try:
#             license_divs = driver.find_elements(By.XPATH, "//div[contains(@class,'license')]")
#             license_numbers = []
#             license_types = []

#             for lic_div in license_divs:
#                 try:
#                     table_rows = lic_div.find_elements(By.XPATH, ".//table[@class='bz-info-table']/tbody/tr")
#                     license_num = ""
#                     license_status = ""
#                     license_type = ""

#                     for row_table in table_rows:
#                         tds = row_table.find_elements(By.TAG_NAME, 'td')
#                         if len(tds) < 2:
#                             continue
#                         label = tds[0].text.strip()
#                         value = tds[1].text.strip()

#                         if label == 'License #':
#                             license_num = value
#                         elif label == 'Status':
#                             license_status = value
#                         elif label == 'Type':
#                             license_type = value

#                     if license_num:
#                         license_numbers.append(license_num)
#                         license_types.append(f"{license_type} ({license_status})" if license_type else license_status)
#                 except Exception:
#                     continue

#             data['License Numbers'] = ", ".join(license_numbers) if license_numbers else ""
#             data['License Types'] = ", ".join(license_types) if license_types else ""
#         except NoSuchElementException:
#             data['License Numbers'] = ""
#             data['License Types'] = ""

#         # -----------------------------
#         # Employee Section
#         # -----------------------------
#         data['President'] = ''
#         data['Officers'] = []
#         data['Other Employees'] = []
#         role_map = {
#             "president": "President",
#             "ceo": "President",
#             "sole owner": "President",
#             "rmo": "RMO",
#             "rme": "RME",
#             "cfo": "CFO",
#             "owner": "Owner",
#             "officer": "Officers"
#         }

#         try:
#             employee_blocks = driver.find_elements(By.XPATH, "//div[@class='employee-description']")
#             for emp in employee_blocks:
#                 try:
#                     name = emp.find_element(By.CLASS_NAME, "main-description").text.strip()
#                     role_text = emp.find_element(By.CLASS_NAME, "sub-description").text.strip().lower()
#                     roles = [r.strip() for r in role_text.replace("pres", "president").split("/")]
#                     mapped_any = False
#                     for role in roles:
#                         for key, col in role_map.items():
#                             if key in role:
#                                 if col == "Officers":
#                                     data['Officers'].append(name)
#                                 else:
#                                     data[col] = name
#                                 mapped_any = True
#                                 break
#                     if not mapped_any and name:
#                         data["Other Employees"].append(name)
#                 except Exception:
#                     continue

#             data['Officers'] = ", ".join(data['Officers']) if data['Officers'] else ""
#             data['Other Employees'] = ", ".join(data['Other Employees']) if data['Other Employees'] else ""
#         except Exception:
#             data['Officers'] = ''
#             data['Other Employees'] = ''

#         print(f"✅ [SUCCESS] {company_name}")
#         return data

#     except Exception as e:
#         msg = f"Error scraping {company_name}"
#         print(f"❌ {msg}")
#         logger.error(msg, extra={'source': 'BuildZoom', 'company': company_name})
#         return {}


#Final code according to new instructions mailing address excluding  zip code city

# import re 
# from selenium.webdriver.common.by import By
# from selenium.common.exceptions import NoSuchElementException, TimeoutException
# import logging
# from logging.handlers import RotatingFileHandler

# # -----------------------------
# # Logging setup
# # -----------------------------
# logger = logging.getLogger("BuildZoom")
# logger.setLevel(logging.INFO)
# handler = RotatingFileHandler("scraper.log", maxBytes=2_000_000, backupCount=5)
# formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(source)s - %(company)s - %(message)s")
# handler.setFormatter(formatter)
# logger.addHandler(handler)

# # -----------------------------
# # Name normalization (keep suffix)
# # -----------------------------
# def normalize_name_keep_suffix(name: str) -> str:
#     """
#     Normalize company name for matching while preserving suffixes like Inc, LLC, Corp.
#     """
#     if not name:
#         return ""
#     name = name.strip().lower()
#     name = name.replace("&", "and")
#     # Remove only non-alphanumeric characters except spaces and dots (to keep "Inc." etc.)
#     name = re.sub(r"[^a-z0-9\s\.]", "", name)
#     # Normalize spaces
#     name = re.sub(r"\s+", " ", name)
#     return name.strip()

# # -----------------------------
# # BuildZoom Scraper
# # -----------------------------
# def scrape_buildzoom(company_name, driver, wait):
#     try:
#         print(f"\n🔎 Scraping: {company_name}")
#         driver.get("https://www.buildzoom.com/")

#         # Browse Contractors tab
#         try:
#             browse_tab = wait.until(
#                 lambda d: d.find_element(By.XPATH, "//div[@class='search-tab-text' and text()='Browse Contractors']")
#             )
#             browse_tab.click()
#         except TimeoutException:
#             msg = "Browse Contractors tab not found"
#             print(f"⚠️ {msg}")
#             logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#             return {}
        
#         # Enter company name
#         search_box = wait.until(lambda d: d.find_element(By.ID, "txt_search_key"))
#         search_box.clear()
#         search_box.send_keys(company_name)

#         # Handle dropdown - first <li>/<a>
#         try:
#             first_link = wait.until(
#                 lambda d: d.find_element(By.XPATH, "//ul[contains(@class,'dropdown-menu')]/li[1]/a")
#             )
#             try:
#                 span_elem = first_link.find_element(By.TAG_NAME, "span")
#                 try:
#                     dropdown_company_name = span_elem.find_element(By.TAG_NAME, "strong").text.strip()
#                 except NoSuchElementException:
#                     dropdown_company_name = span_elem.text.strip()
#             except NoSuchElementException:
#                 dropdown_company_name = first_link.text.strip()

#             if normalize_name_keep_suffix(dropdown_company_name) != normalize_name_keep_suffix(company_name):
#                 msg = f"First dropdown company mismatch -> found '{dropdown_company_name}'"
#                 print(f"⚠️ {msg}")
#                 logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#                 return {}

#             first_link.click()
#         except (TimeoutException, NoSuchElementException):
#             msg = "Dropdown first company not found"
#             print(f"⚠️ {msg}")
#             logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#             return {}

#         # Optional search button
#         try:
#             search_button = driver.find_element(By.XPATH, "//button[@type='submit' and contains(text(),'Search')]")
#             search_button.click()
#         except NoSuchElementException:
#             pass

#         # Check search results for exact match
#         try:
#             result_links = wait.until(
#                 lambda d: d.find_elements(By.XPATH, "//div[@class='contractor-details-header']/a[contains(@href,'/contractor/')]")
#             )
#             profile_link = None
#             for link_elem in result_links:
#                 if normalize_name_keep_suffix(link_elem.text.strip()) == normalize_name_keep_suffix(company_name):
#                     profile_link = link_elem.get_attribute("href")
#                     break
#             if not profile_link:
#                 msg = "No exact company match found"
#                 print(f"⚠️ {msg}")
#                 logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#                 return {}
#         except TimeoutException:
#             msg = "No contractor profile found"
#             print(f"⚠️ {msg}")
#             logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
#             return {}

#         driver.get(profile_link)
#         data = {"BuildZoom Profile": profile_link}

#         # Phone
#         try:
#             phone_elem = driver.find_element(By.XPATH, "//span[@class='phone']//a")
#             data['Phone'] = phone_elem.text.strip() if phone_elem.text.strip() else ''
#         except NoSuchElementException:
#             data['Phone'] = ''

#         # Address (Modified to exclude city & zip from Mailing Address)
#         try:
#             addr_elem = driver.find_element(By.XPATH, "//div[@class='street-address']")
#             address_text = addr_elem.text.strip()
#             if address_text:
#                 # Extract City
#                 city_match = re.search(r",\s*([A-Za-z ]+)", address_text)
#                 city = city_match.group(1).strip() if city_match else ''

#                 # Extract Zip Code
#                 zip_matches = re.findall(r"\b\d{5}(?:-\d{4})?\b", address_text)
#                 zipcode = zip_matches[-1] if zip_matches else ''

#                 # Remove city and zip from Mailing Address
#                 mailing_address = address_text
#                 if city:
#                     mailing_address = mailing_address.replace(city, "").strip(", ").strip()
#                 if zipcode:
#                     mailing_address = mailing_address.replace(zipcode, "").strip(", ").strip()

#                 data['Mailing Address'] = mailing_address
#                 data['City'] = city
#                 data['Zip Code'] = zipcode
#         except NoSuchElementException:
#             data['Mailing Address'] = data.get('Mailing Address', '')
#             data['City'] = data.get('City', '')
#             data['Zip Code'] = data.get('Zip Code', '')

#         # -----------------------------
#         # License table (multiple licenses)
#         # -----------------------------
#         try:
#             license_divs = driver.find_elements(By.XPATH, "//div[contains(@class,'license')]")
#             license_numbers = []
#             license_types = []

#             for lic_div in license_divs:
#                 try:
#                     table_rows = lic_div.find_elements(By.XPATH, ".//table[@class='bz-info-table']/tbody/tr")
#                     license_num = ""
#                     license_status = ""
#                     license_type = ""

#                     for row_table in table_rows:
#                         tds = row_table.find_elements(By.TAG_NAME, 'td')
#                         if len(tds) < 2:
#                             continue
#                         label = tds[0].text.strip()
#                         value = tds[1].text.strip()

#                         if label == 'License #':
#                             license_num = value
#                         elif label == 'Status':
#                             license_status = value
#                         elif label == 'Type':
#                             license_type = value

#                     if license_num:
#                         license_numbers.append(license_num)
#                         license_types.append(f"{license_type} ({license_status})" if license_type else license_status)
#                 except Exception:
#                     continue

#             data['License Numbers'] = ", ".join(license_numbers) if license_numbers else ""
#             data['License Types'] = ", ".join(license_types) if license_types else ""
#         except NoSuchElementException:
#             data['License Numbers'] = ""
#             data['License Types'] = ""

#         # -----------------------------
#         # Employee Section
#         # -----------------------------
#         data['President'] = ''
#         data['Officers'] = []
#         data['Other Employees'] = []
#         role_map = {
#             "president": "President",
#             "ceo": "President",
#             "sole owner": "President",
#             "rmo": "RMO",
#             "rme": "RME",
#             "cfo": "CFO",
#             "owner": "Owner",
#             "officer": "Officers"
#         }

#         try:
#             employee_blocks = driver.find_elements(By.XPATH, "//div[@class='employee-description']")
#             for emp in employee_blocks:
#                 try:
#                     name = emp.find_element(By.CLASS_NAME, "main-description").text.strip()
#                     role_text = emp.find_element(By.CLASS_NAME, "sub-description").text.strip().lower()
#                     roles = [r.strip() for r in role_text.replace("pres", "president").split("/")]
#                     mapped_any = False
#                     for role in roles:
#                         for key, col in role_map.items():
#                             if key in role:
#                                 if col == "Officers":
#                                     data['Officers'].append(name)
#                                 else:
#                                     data[col] = name
#                                 mapped_any = True
#                                 break
#                     if not mapped_any and name:
#                         data["Other Employees"].append(name)
#                 except Exception:
#                     continue

#             data['Officers'] = ", ".join(data['Officers']) if data['Officers'] else ""
#             data['Other Employees'] = ", ".join(data['Other Employees']) if data['Other Employees'] else ""
#         except Exception:
#             data['Officers'] = ''
#             data['Other Employees'] = ''

#         print(f"✅ [SUCCESS] {company_name}")
#         return data

#     except Exception as e:
#         msg = f"Error scraping {company_name}"
#         print(f"❌ {msg}")
#         logger.error(msg, extra={'source': 'BuildZoom', 'company': company_name})
#         return {}



# Final version 
import re 
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import logging
from logging.handlers import RotatingFileHandler

# -----------------------------
# Logging setup
# -----------------------------
logger = logging.getLogger("BuildZoom")
logger.setLevel(logging.INFO)
handler = RotatingFileHandler("scraper.log", maxBytes=2_000_000, backupCount=5)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(source)s - %(company)s - %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

# -----------------------------
# Name normalization (keep suffix)
# -----------------------------
def normalize_name_keep_suffix(name: str) -> str:
    if not name:
        return ""
    name = name.strip().lower()
    name = name.replace("&", "and")
    name = re.sub(r"[^a-z0-9\s\.]", "", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip()

# -----------------------------
# Helper function: Extract street address only
# -----------------------------
def extract_street_address(address):
    """
    Extracts only the street portion of an address, removing city, state, and zip.
    Handles PO Boxes and multi-line addresses.
    """
    if not address:
        return ""
    
    lines = [line.strip() for line in re.split(r'\r?\n', address) if line.strip()]
    for line in lines:
        # Match PO Box or street number + street name
        match = re.match(r"^(P\s*O\s*BOX\s*\d+|\d+\s+[A-Za-z0-9\s]+)", line, flags=re.I)
        if match:
            street = match.group(0).strip()
            return street
    # Fallback: take first line
    return lines[0] if lines else ""

# -----------------------------
# BuildZoom Scraper
# -----------------------------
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
            msg = "Browse Contractors tab not found"
            print(f"⚠️ {msg}")
            logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
            return {}
        
        # Enter company name
        search_box = wait.until(lambda d: d.find_element(By.ID, "txt_search_key"))
        search_box.clear()
        search_box.send_keys(company_name)

        # Handle dropdown - first <li>/<a>
        try:
            first_link = wait.until(
                lambda d: d.find_element(By.XPATH, "//ul[contains(@class,'dropdown-menu')]/li[1]/a")
            )
            try:
                span_elem = first_link.find_element(By.TAG_NAME, "span")
                try:
                    dropdown_company_name = span_elem.find_element(By.TAG_NAME, "strong").text.strip()
                except NoSuchElementException:
                    dropdown_company_name = span_elem.text.strip()
            except NoSuchElementException:
                dropdown_company_name = first_link.text.strip()

            if normalize_name_keep_suffix(dropdown_company_name) != normalize_name_keep_suffix(company_name):
                msg = f"First dropdown company mismatch -> found '{dropdown_company_name}'"
                print(f"⚠️ {msg}")
                logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
                return {}

            first_link.click()
        except (TimeoutException, NoSuchElementException):
            msg = "Dropdown first company not found"
            print(f"⚠️ {msg}")
            logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
            return {}

        # Optional search button
        try:
            search_button = driver.find_element(By.XPATH, "//button[@type='submit' and contains(text(),'Search')]")
            search_button.click()
        except NoSuchElementException:
            pass

        # Check search results for exact match
        try:
            result_links = wait.until(
                lambda d: d.find_elements(By.XPATH, "//div[@class='contractor-details-header']/a[contains(@href,'/contractor/')]")
            )
            profile_link = None
            for link_elem in result_links:
                if normalize_name_keep_suffix(link_elem.text.strip()) == normalize_name_keep_suffix(company_name):
                    profile_link = link_elem.get_attribute("href")
                    break
            if not profile_link:
                msg = "No exact company match found"
                print(f"⚠️ {msg}")
                logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
                return {}
        except TimeoutException:
            msg = "No contractor profile found"
            print(f"⚠️ {msg}")
            logger.warning(msg, extra={'source': 'BuildZoom', 'company': company_name})
            return {}

        driver.get(profile_link)
        data = {"BuildZoom Profile": profile_link}

        # Phone
        try:
            phone_elem = driver.find_element(By.XPATH, "//span[@class='phone']//a")
            data['Phone'] = phone_elem.text.strip() if phone_elem.text.strip() else ''
        except NoSuchElementException:
            data['Phone'] = ''

        # -----------------------------
        # Address (Modified to exclude city & zip)
        # -----------------------------
        try:
            addr_elem = driver.find_element(By.XPATH, "//div[@class='street-address']")
            address_text = addr_elem.text.strip()
            if address_text:
                mailing_address = extract_street_address(address_text)
                data['Mailing Address'] = mailing_address
        except NoSuchElementException:
            data['Mailing Address'] = ''

        # -----------------------------
        # License table (multiple licenses)
        # -----------------------------
        try:
            license_divs = driver.find_elements(By.XPATH, "//div[contains(@class,'license')]")
            license_numbers = []
            license_types = []

            for lic_div in license_divs:
                try:
                    table_rows = lic_div.find_elements(By.XPATH, ".//table[@class='bz-info-table']/tbody/tr")
                    license_num = ""
                    license_status = ""
                    license_type = ""

                    for row_table in table_rows:
                        tds = row_table.find_elements(By.TAG_NAME, 'td')
                        if len(tds) < 2:
                            continue
                        label = tds[0].text.strip()
                        value = tds[1].text.strip()

                        if label == 'License #':
                            license_num = value
                        elif label == 'Status':
                            license_status = value
                        elif label == 'Type':
                            license_type = value

                    if license_num:
                        license_numbers.append(license_num)
                        license_types.append(f"{license_type} ({license_status})" if license_type else license_status)
                except Exception:
                    continue

            data['License Numbers'] = ", ".join(license_numbers) if license_numbers else ""
            data['License Types'] = ", ".join(license_types) if license_types else ""
        except NoSuchElementException:
            data['License Numbers'] = ""
            data['License Types'] = ""

        # -----------------------------
        # Employee Section
        # -----------------------------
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
                    if not mapped_any and name:
                        data["Other Employees"].append(name)
                except Exception:
                    continue

            data['Officers'] = ", ".join(data['Officers']) if data['Officers'] else ""
            data['Other Employees'] = ", ".join(data['Other Employees']) if data['Other Employees'] else ""
        except Exception:
            data['Officers'] = ''
            data['Other Employees'] = ''

        print(f"✅ [SUCCESS] {company_name}")
        return data

    except Exception as e:
        msg = f"Error scraping {company_name}"
        print(f"❌ {msg}")
        logger.error(msg, extra={'source': 'BuildZoom', 'company': company_name})
        return {}
