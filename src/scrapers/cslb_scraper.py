# Final optmized code to test scraper independently

# import re
# import pandas as pd
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from webdriver_manager.chrome import ChromeDriverManager
# from datetime import datetime

# # -------------------------
# # Input / Output files
# # -------------------------
# input_file = r"C:\Users\Admin\Projects\construction_company-scraper\src\scrapers\companies.xlsx"
# output_file = "cslb_output.xlsx"

# # -------------------------
# # Helper functions
# # -------------------------
# def parse_business_info(text):
#     if not text:
#         return "", "", "", ""

#     text = re.sub(r'<br\s*/?>', '\n', text, flags=re.I)
#     lines = [ln.strip() for ln in re.split(r'\r?\n', text) if ln.strip()]
#     full_text = " ".join(lines)

#     # Extract phone
#     phone_match = re.search(r'\(?\d{3}\)?[\s\.\-]?\d{3}[\s\.\-]?\d{4}', full_text)
#     phone = phone_match.group(0).strip() if phone_match else ""

#     # Extract zip code
#     zip_match = re.search(r'\b\d{5}(?:-\d{4})?\b', full_text)
#     zip_code = zip_match.group(0) if zip_match else ""

#     # Find city line (contains CA or zip code)
#     city_line = ""
#     for ln in lines:
#         if re.search(r'\bCA\b', ln, flags=re.I) or re.search(r'\b\d{5}(?:-\d{4})?\b', ln):
#             city_line = ln
#             break

#     city = ""
#     if city_line:
#         city_tmp = re.sub(r'\bCA\b', '', city_line, flags=re.I)
#         city_tmp = re.sub(r'\b\d{5}(?:-\d{4})?\b', '', city_tmp).strip().strip(',').strip()
#         city = city_tmp

#     # ---- Skip company name lines ----
#     start_idx = 1  # always skip first line
#     if len(lines) > 1:
#         second = lines[1]
#         # If 2nd line looks like part of company name (no digits, no CA, no zip)
#         if not re.search(r'\d', second) and not re.search(r'\bCA\b', second, flags=re.I) and not re.search(r'\b\d{5}(?:-\d{4})?\b', second):
#             start_idx = 2

#     # Collect mailing address INCLUDING city line
#     mailing_lines = []
#     for ln in lines[start_idx:]:
#         if phone and phone in ln:
#             continue
#         mailing_lines.append(ln)

#     # Join lines to form full mailing address
#     mailing_address = ", ".join(mailing_lines).strip()

#     return mailing_address, city, zip_code, phone


# def extract_date_from_text(text):
#     if not text:
#         return None

#     patterns = [
#         r'(\d{1,2}/\d{1,2}/\d{4})',
#         r'(\d{1,2}/\d{1,2}/\d{2})',
#         r'([A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})',
#         r'(\d{4}-\d{2}-\d{2})'
#     ]

#     found = None
#     for p in patterns:
#         m = re.search(p, text)
#         if m:
#             found = m.group(1)
#             break
#     if not found:
#         found = text.split()[0]

#     fmts = ["%m/%d/%Y", "%m/%d/%y", "%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"]
#     for fmt in fmts:
#         try:
#             return datetime.strptime(found, fmt)
#         except Exception:
#             continue
#     return None


# def calculate_years_in_business_from_date(issue_dt):
#     if not issue_dt:
#         return ""
#     today = datetime.now()
#     years = today.year - issue_dt.year
#     if (today.month, today.day) < (issue_dt.month, issue_dt.day):
#         years -= 1
#     return years if years >= 0 else 0


# # Selenium setup
# options = webdriver.ChromeOptions()
# options.add_argument("--start-maximized")
# driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
# wait = WebDriverWait(driver, 10)


# def safe_text_by_id(element_id):
#     try:
#         return driver.find_element(By.ID, element_id).text.strip()
#     except Exception:
#         return ""


# # Scraper function
# def scrape_cslb(company_name):
#     url = "https://www2.cslb.ca.gov/OnlineServices/CheckLicenseII/CheckLicense.aspx"
#     driver.get(url)
#     print(f"🌐 Navigated to CSLB page for: {company_name}")

#     try:
#         wait.until(EC.element_to_be_clickable((By.ID, "BusNameButton"))).click()
#         search_input = wait.until(EC.presence_of_element_located((By.ID, "MainContent_NextName")))
#         search_input.clear()
#         search_input.send_keys(company_name)
#         driver.find_element(By.ID, "MainContent_Contractor_Business_Name_Button").click()

#         wait.until(EC.presence_of_element_located((By.ID, "MainContent_dlMain")))
#         rows = driver.find_elements(By.XPATH, '//table[@id="MainContent_dlMain"]/tbody/tr')
#         if not rows:
#             print(f"⚠️ No results found for: {company_name}")
#             return {}

#         result_name = safe_text_by_id("MainContent_dlMain_lblName_0")
#         if not result_name or company_name.upper() not in result_name.upper():
#             print(f"⚠️ Name mismatch for '{company_name}' -> found '{result_name}'")
#             return {}

#         license_number = safe_text_by_id("MainContent_dlMain_hlLicense_0")  
#         city_summary = safe_text_by_id("MainContent_dlMain_lblCity_0")
#         status = safe_text_by_id("MainContent_dlMain_lblLicenseStatus_0")

#         try:
#             driver.find_element(By.ID, "MainContent_dlMain_hlLicense_0").click()
#             wait.until(EC.presence_of_element_located((By.ID, "MainContent_BusInfo")))
#         except Exception:
#             pass

#         bus_info = safe_text_by_id("MainContent_BusInfo")
#         entity = safe_text_by_id("MainContent_Entity")
#         issue_text = safe_text_by_id("MainContent_IssDt")

#         mailing_address, parsed_city, zip_code, phone = parse_business_info(bus_info)
#         final_city = parsed_city if parsed_city else city_summary

#         issue_dt = extract_date_from_text(issue_text)
#         years_in_business = calculate_years_in_business_from_date(issue_dt)

#         return {
#             "Mailing Address": mailing_address,
#             "City": final_city,
#             "Zip Code": zip_code,
#             "Phone": phone,
#             "License Numbers": license_number,
#             "License Types": status,
#             "Business Type": entity,
#             "Years in Business": years_in_business
#         }

#     except Exception:
#         return {}


# # Main 
# columns = [
#     "#", "Construction Company Name", "Mailing Address", "City", "Zip Code",
#     "CFO", "President", "RMO", "RME", "Email", "Phone", "Website",
#     "License Numbers", "License Types", "Business Type", "Years in Business", "Employees"
# ]

# df = pd.read_excel(input_file)
# results = []

# for idx, row in df.iterrows():
#     company = row.get("Construction Company Name", "")
#     print(f"\n🔎 Starting scrape for: {company}")
#     scraped_data = scrape_cslb(company)

#     merged_row = row.to_dict()
#     for col, val in scraped_data.items():
#         merged_row[col] = val

#     results.append(merged_row)

# out_df = pd.DataFrame(results, columns=columns)

# # Drop fully empty columns
# out_df = out_df.dropna(axis=1, how="all")

# out_df.to_excel(output_file, index=False)
# print(f"\n✅ All scraping done. Results saved to {output_file}")

# driver.quit()

# # Final integration code with logging, error handling and name normalization with mailing adress including city & zip code 

# import re
# from datetime import datetime
# from selenium.webdriver.common.by import By
# import logging
# from logging.handlers import RotatingFileHandler

# # -----------------------------
# # Logging setup
# # -----------------------------
# logger = logging.getLogger("CSLB")
# logger.setLevel(logging.INFO)
# handler = RotatingFileHandler("scraper.log", maxBytes=2_000_000, backupCount=5)
# formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(source)s - %(company)s - %(message)s")
# handler.setFormatter(formatter)
# logger.addHandler(handler)

# # Name normalization (keep suffix)
# def normalize_name(name: str) -> str:
#     if not name:
#         return ""
#     name = name.lower().strip()
#     name = name.replace("&", "and")
#     name = re.sub(r"[^a-z0-9\s]", "", name)
#     name = re.sub(r"\s+", " ", name)
#     return name.strip()

# # -----------------------------
# # Helper functions
# # -----------------------------
# def parse_business_info(text):
#     if not text:
#         return "", "", "", ""
#     text = re.sub(r'<br\s*/?>', '\n', text, flags=re.I)
#     lines = [ln.strip() for ln in re.split(r'\r?\n', text) if ln.strip()]
#     full_text = " ".join(lines)

#     phone_match = re.search(r'\(?\d{3}\)?[\s\.\-]?\d{3}[\s\.\-]?\d{4}', full_text)
#     phone = phone_match.group(0).strip() if phone_match else ""

#     zip_match = re.search(r'\b\d{5}(?:-\d{4})?\b', full_text)
#     zip_code = zip_match.group(0) if zip_match else ""

#     city_line = ""
#     for ln in lines:
#         if re.search(r'\bCA\b', ln, flags=re.I) or re.search(r'\b\d{5}(?:-\d{4})?\b', ln):
#             city_line = ln
#             break
#     city = ""
#     if city_line:
#         city_tmp = re.sub(r'\bCA\b', '', city_line, flags=re.I)
#         city_tmp = re.sub(r'\b\d{5}(?:-\d{4})?\b', '', city_tmp).strip().strip(',').strip()
#         city = city_tmp

#     start_idx = 1
#     if len(lines) > 1:
#         second = lines[1]
#         if not re.search(r'\d', second) and not re.search(r'\bCA\b', second, flags=re.I) and not re.search(r'\b\d{5}(?:-\d{4})?\b', second):
#             start_idx = 2

#     mailing_lines = []
#     for ln in lines[start_idx:]:
#         if phone and phone in ln:
#             continue
#         mailing_lines.append(ln)

#     mailing_address = ", ".join(mailing_lines).strip()
#     return mailing_address, city, zip_code, phone

# def extract_date_from_text(text):
#     if not text:
#         return None
#     patterns = [
#         r'(\d{1,2}/\d{1,2}/\d{4})',
#         r'(\d{1,2}/\d{1,2}/\d{2})',
#         r'([A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})',
#         r'(\d{4}-\d{2}-\d{2})'
#     ]
#     found = None
#     for p in patterns:
#         m = re.search(p, text)
#         if m:
#             found = m.group(1)
#             break
#     if not found:
#         found = text.split()[0]
#     fmts = ["%m/%d/%Y", "%m/%d/%y", "%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"]
#     for fmt in fmts:
#         try:
#             return datetime.strptime(found, fmt)
#         except Exception:
#             continue
#     return None

# def safe_text_by_id(driver, element_id):
#     try:
#         return driver.find_element(By.ID, element_id).text.strip()
#     except Exception:
#         return ""

# # -----------------------------
# # CSLB scraper function
# # -----------------------------
# def scrape_cslb(company_name, driver, wait):
#     url = "https://www2.cslb.ca.gov/OnlineServices/CheckLicenseII/CheckLicense.aspx"
#     driver.get(url)
#     print(f"🌐 Navigated to CSLB page for: {company_name}")

#     try:
#         wait.until(lambda d: d.find_element(By.ID, "BusNameButton")).click()
#         search_input = wait.until(lambda d: d.find_element(By.ID, "MainContent_NextName"))
#         search_input.clear()
#         search_input.send_keys(company_name)
#         driver.find_element(By.ID, "MainContent_Contractor_Business_Name_Button").click()
#         wait.until(lambda d: d.find_element(By.ID, "MainContent_dlMain"))

#         result_name = safe_text_by_id(driver, "MainContent_dlMain_lblName_0")
#         if not result_name or normalize_name(company_name) != normalize_name(result_name):
#             msg = f"Name mismatch '{company_name}' -> found '{result_name}'"
#             print(f"⚠️ {msg}")
#             logger.warning(msg, extra={'source': 'CSLB', 'company': company_name})
#             return {}

#         license_number = safe_text_by_id(driver, "MainContent_dlMain_hlLicense_0")
#         city_summary = safe_text_by_id(driver, "MainContent_dlMain_lblCity_0")
#         status = safe_text_by_id(driver, "MainContent_dlMain_lblLicenseStatus_0")

#         try:
#             driver.find_element(By.ID, "MainContent_dlMain_hlLicense_0").click()
#             wait.until(lambda d: d.find_element(By.ID, "MainContent_BusInfo"))
#         except Exception:
#             pass

#         bus_info = safe_text_by_id(driver, "MainContent_BusInfo")
#         entity = safe_text_by_id(driver, "MainContent_Entity")
#         issue_text = safe_text_by_id(driver, "MainContent_IssDt")

#         mailing_address, parsed_city, zip_code, phone = parse_business_info(bus_info)
#         final_city = parsed_city if parsed_city else city_summary
#         issue_dt = extract_date_from_text(issue_text)

#         # Updated logic for Years in Business
#         if issue_dt:
#             years_in_business = f"Since {issue_dt.year}"
#         else:
#             years_in_business = ""

#         print(f"✅ CSLB scraping completed for: {company_name}")
#         return {
#             "Mailing Address": mailing_address,
#             "City": final_city,
#             "Zip Code": zip_code,
#             "Phone": phone,
#             "License Numbers": license_number,
#             "License Types": status,
#             "Business Type": entity,
#             "Years in Business": years_in_business
#         }

#     except Exception as e:
#         msg = f"Error scraping {company_name}"
#         print(f"❌ {msg}")
#         logger.error(msg, extra={'source': 'CSLB', 'company': company_name})
#         return {}

# Final coode

# import re
# from datetime import datetime
# from selenium.webdriver.common.by import By
# import logging
# from logging.handlers import RotatingFileHandler

# # -----------------------------
# # Logging setup
# # -----------------------------
# logger = logging.getLogger("CSLB")
# logger.setLevel(logging.INFO)
# handler = RotatingFileHandler("scraper.log", maxBytes=2_000_000, backupCount=5)
# formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(source)s - %(company)s - %(message)s")
# handler.setFormatter(formatter)
# logger.addHandler(handler)

# # Name normalization (keep suffix)
# def normalize_name(name: str) -> str:
#     if not name:
#         return ""
#     name = name.lower().strip()
#     name = name.replace("&", "and")
#     name = re.sub(r"[^a-z0-9\s]", "", name)
#     name = re.sub(r"\s+", " ", name)
#     return name.strip()

# # -----------------------------
# # Helper functions
# # -----------------------------
# def parse_business_info(text):
#     if not text:
#         return "", "", "", ""
#     text = re.sub(r'<br\s*/?>', '\n', text, flags=re.I)
#     lines = [ln.strip() for ln in re.split(r'\r?\n', text) if ln.strip()]
#     full_text = " ".join(lines)

#     phone_match = re.search(r'\(?\d{3}\)?[\s\.\-]?\d{3}[\s\.\-]?\d{4}', full_text)
#     phone = phone_match.group(0).strip() if phone_match else ""

#     zip_match = re.search(r'\b\d{5}(?:-\d{4})?\b', full_text)
#     zip_code = zip_match.group(0) if zip_match else ""

#     city_line = ""
#     for ln in lines:
#         if re.search(r'\bCA\b', ln, flags=re.I) or re.search(r'\b\d{5}(?:-\d{4})?\b', ln):
#             city_line = ln
#             break
#     city = ""
#     if city_line:
#         city_tmp = re.sub(r'\bCA\b', '', city_line, flags=re.I)
#         city_tmp = re.sub(r'\b\d{5}(?:-\d{4})?\b', '', city_tmp).strip().strip(',').strip()
#         city = city_tmp

#     start_idx = 1
#     if len(lines) > 1:
#         second = lines[1]
#         if not re.search(r'\d', second) and not re.search(r'\bCA\b', second, flags=re.I) and not re.search(r'\b\d{5}(?:-\d{4})?\b', second):
#             start_idx = 2

#     mailing_lines = []
#     for ln in lines[start_idx:]:
#         if phone and phone in ln:
#             continue
#         mailing_lines.append(ln)

#     mailing_address = ", ".join(mailing_lines).strip()

#     # -----------------------------
#     # NEW LOGIC: Remove city + zip from mailing address
#     # -----------------------------
#     if city:
#         mailing_address = mailing_address.replace(city, "").strip(", ").strip()
#     if zip_code:
#         mailing_address = mailing_address.replace(zip_code, "").strip(", ").strip()

#     return mailing_address, city, zip_code, phone

# def extract_date_from_text(text):
#     if not text:
#         return None
#     patterns = [
#         r'(\d{1,2}/\d{1,2}/\d{4})',
#         r'(\d{1,2}/\d{1,2}/\d{2})',
#         r'([A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})',
#         r'(\d{4}-\d{2}-\d{2})'
#     ]
#     found = None
#     for p in patterns:
#         m = re.search(p, text)
#         if m:
#             found = m.group(1)
#             break
#     if not found:
#         found = text.split()[0]
#     fmts = ["%m/%d/%Y", "%m/%d/%y", "%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"]
#     for fmt in fmts:
#         try:
#             return datetime.strptime(found, fmt)
#         except Exception:
#             continue
#     return None

# def safe_text_by_id(driver, element_id):
#     try:
#         return driver.find_element(By.ID, element_id).text.strip()
#     except Exception:
#         return ""

# # -----------------------------
# # CSLB scraper function
# # -----------------------------
# def scrape_cslb(company_name, driver, wait):
#     url = "https://www2.cslb.ca.gov/OnlineServices/CheckLicenseII/CheckLicense.aspx"
#     driver.get(url)
#     print(f"🌐 Navigated to CSLB page for: {company_name}")

#     try:
#         wait.until(lambda d: d.find_element(By.ID, "BusNameButton")).click()
#         search_input = wait.until(lambda d: d.find_element(By.ID, "MainContent_NextName"))
#         search_input.clear()
#         search_input.send_keys(company_name)
#         driver.find_element(By.ID, "MainContent_Contractor_Business_Name_Button").click()
#         wait.until(lambda d: d.find_element(By.ID, "MainContent_dlMain"))

#         result_name = safe_text_by_id(driver, "MainContent_dlMain_lblName_0")
#         if not result_name or normalize_name(company_name) != normalize_name(result_name):
#             msg = f"Name mismatch '{company_name}' -> found '{result_name}'"
#             print(f"⚠️ {msg}")
#             logger.warning(msg, extra={'source': 'CSLB', 'company': company_name})
#             return {}

#         license_number = safe_text_by_id(driver, "MainContent_dlMain_hlLicense_0")
#         city_summary = safe_text_by_id(driver, "MainContent_dlMain_lblCity_0")
#         status = safe_text_by_id(driver, "MainContent_dlMain_lblLicenseStatus_0")

#         try:
#             driver.find_element(By.ID, "MainContent_dlMain_hlLicense_0").click()
#             wait.until(lambda d: d.find_element(By.ID, "MainContent_BusInfo"))
#         except Exception:
#             pass

#         bus_info = safe_text_by_id(driver, "MainContent_BusInfo")
#         entity = safe_text_by_id(driver, "MainContent_Entity")
#         issue_text = safe_text_by_id(driver, "MainContent_IssDt")

#         mailing_address, parsed_city, zip_code, phone = parse_business_info(bus_info)
#         final_city = parsed_city if parsed_city else city_summary
#         issue_dt = extract_date_from_text(issue_text)

#         # Updated logic for Years in Business
#         if issue_dt:
#             years_in_business = f"Since {issue_dt.year}"
#         else:
#             years_in_business = ""

#         print(f"✅ CSLB scraping completed for: {company_name}")
#         return {
#             "Mailing Address": mailing_address,
#             "City": final_city,
#             "Zip Code": zip_code,
#             "Phone": phone,
#             "License Numbers": license_number,
#             "License Types": status,
#             "Business Type": entity,
#             "Years in Business": years_in_business
#         }

#     except Exception as e:
#         msg = f"Error scraping {company_name}"
#         print(f"❌ {msg}")
#         logger.error(msg, extra={'source': 'CSLB', 'company': company_name})
#         return {}


#Final version 
import re
from datetime import datetime
from selenium.webdriver.common.by import By
import logging
from logging.handlers import RotatingFileHandler

# -----------------------------
# Logging setup
# -----------------------------
logger = logging.getLogger("CSLB")
logger.setLevel(logging.INFO)
handler = RotatingFileHandler("scraper.log", maxBytes=2_000_000, backupCount=5)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(source)s - %(company)s - %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

# Name normalization (keep suffix)
def normalize_name(name: str) -> str:
    if not name:
        return ""
    name = name.lower().strip()
    name = name.replace("&", "and")
    name = re.sub(r"[^a-z0-9\s]", "", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip()

# -----------------------------
# Helper functions
# -----------------------------
def extract_street_address(address):
    """
    Extracts only the street address from a mailing address,
    removing city, state, and zip.
    Handles edge cases like multi-line addresses or missing data.
    """
    if not address:
        return ""
    
    # Split into words and find the first part that looks like street address
    lines = [line.strip() for line in re.split(r'\r?\n', address) if line.strip()]
    for line in lines:
        # Look for line starting with number (house/building number)
        match = re.match(r"^\d+\s+[A-Za-z0-9\s]+", line)
        if match:
            street = match.group(0).strip()
            return street
    # Fallback: take first line if no number detected
    return lines[0] if lines else ""

def parse_business_info(text):
    if not text:
        return "", "", "", ""
    text = re.sub(r'<br\s*/?>', '\n', text, flags=re.I)
    lines = [ln.strip() for ln in re.split(r'\r?\n', text) if ln.strip()]
    full_text = " ".join(lines)

    phone_match = re.search(r'\(?\d{3}\)?[\s\.\-]?\d{3}[\s\.\-]?\d{4}', full_text)
    phone = phone_match.group(0).strip() if phone_match else ""

    zip_match = re.search(r'\b\d{5}(?:-\d{4})?\b', full_text)
    zip_code = zip_match.group(0) if zip_match else ""

    city_line = ""
    for ln in lines:
        if re.search(r'\bCA\b', ln, flags=re.I) or re.search(r'\b\d{5}(?:-\d{4})?\b', ln):
            city_line = ln
            break
    city = ""
    if city_line:
        city_tmp = re.sub(r'\bCA\b', '', city_line, flags=re.I)
        city_tmp = re.sub(r'\b\d{5}(?:-\d{4})?\b', '', city_tmp).strip().strip(',').strip()
        city = city_tmp

    start_idx = 1
    if len(lines) > 1:
        second = lines[1]
        if not re.search(r'\d', second) and not re.search(r'\bCA\b', second, flags=re.I) and not re.search(r'\b\d{5}(?:-\d{4})?\b', second):
            start_idx = 2

    mailing_lines = []
    for ln in lines[start_idx:]:
        if phone and phone in ln:
            continue
        mailing_lines.append(ln)

    mailing_address_raw = " ".join(mailing_lines).strip()
    
    # -----------------------------
    # NEW LOGIC: Extract only street address (universal)
    # -----------------------------
    mailing_address = extract_street_address(mailing_address_raw)

    return mailing_address, city, zip_code, phone

def extract_date_from_text(text):
    if not text:
        return None
    patterns = [
        r'(\d{1,2}/\d{1,2}/\d{4})',
        r'(\d{1,2}/\d{1,2}/\d{2})',
        r'([A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})',
        r'(\d{4}-\d{2}-\d{2})'
    ]
    found = None
    for p in patterns:
        m = re.search(p, text)
        if m:
            found = m.group(1)
            break
    if not found:
        found = text.split()[0]
    fmts = ["%m/%d/%Y", "%m/%d/%y", "%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"]
    for fmt in fmts:
        try:
            return datetime.strptime(found, fmt)
        except Exception:
            continue
    return None

def safe_text_by_id(driver, element_id):
    try:
        return driver.find_element(By.ID, element_id).text.strip()
    except Exception:
        return ""

# -----------------------------
# CSLB scraper function
# -----------------------------
def scrape_cslb(company_name, driver, wait):
    url = "https://www2.cslb.ca.gov/OnlineServices/CheckLicenseII/CheckLicense.aspx"
    driver.get(url)
    print(f"🌐 Navigated to CSLB page for: {company_name}")

    try:
        wait.until(lambda d: d.find_element(By.ID, "BusNameButton")).click()
        search_input = wait.until(lambda d: d.find_element(By.ID, "MainContent_NextName"))
        search_input.clear()
        search_input.send_keys(company_name)
        driver.find_element(By.ID, "MainContent_Contractor_Business_Name_Button").click()
        wait.until(lambda d: d.find_element(By.ID, "MainContent_dlMain"))

        result_name = safe_text_by_id(driver, "MainContent_dlMain_lblName_0")
        if not result_name or normalize_name(company_name) != normalize_name(result_name):
            msg = f"Name mismatch '{company_name}' -> found '{result_name}'"
            print(f"⚠️ {msg}")
            logger.warning(msg, extra={'source': 'CSLB', 'company': company_name})
            return {}

        license_number = safe_text_by_id(driver, "MainContent_dlMain_hlLicense_0")
        city_summary = safe_text_by_id(driver, "MainContent_dlMain_lblCity_0")
        status = safe_text_by_id(driver, "MainContent_dlMain_lblLicenseStatus_0")

        try:
            driver.find_element(By.ID, "MainContent_dlMain_hlLicense_0").click()
            wait.until(lambda d: d.find_element(By.ID, "MainContent_BusInfo"))
        except Exception:
            pass

        bus_info = safe_text_by_id(driver, "MainContent_BusInfo")
        entity = safe_text_by_id(driver, "MainContent_Entity")
        issue_text = safe_text_by_id(driver, "MainContent_IssDt")

        mailing_address, parsed_city, zip_code, phone = parse_business_info(bus_info)
        final_city = parsed_city if parsed_city else city_summary
        issue_dt = extract_date_from_text(issue_text)

        # Updated logic for Years in Business
        if issue_dt:
            years_in_business = f"Since {issue_dt.year}"
        else:
            years_in_business = ""

        print(f"✅ CSLB scraping completed for: {company_name}")
        return {
            "Mailing Address": mailing_address,
            "City": final_city,
            "Zip Code": zip_code,
            "Phone": phone,
            "License Numbers": license_number,
            "License Types": status,
            "Business Type": entity,
            "Years in Business": years_in_business
        }

    except Exception as e:
        msg = f"Error scraping {company_name}"
        print(f"❌ {msg}")
        logger.error(msg, extra={'source': 'CSLB', 'company': company_name})
        return {}
