# # #Final main file code 

# # import pandas as pd
# # from selenium import webdriver
# # from selenium.webdriver.chrome.service import Service
# # from selenium.webdriver.support.ui import WebDriverWait
# # from selenium.webdriver.chrome.options import Options
# # from webdriver_manager.chrome import ChromeDriverManager
# # from cslb_scraper import scrape_cslb
# # from buildzoom_scraper import scrape_buildzoom
# # from growjo_scraper import scrape_growjo_company
# # from public_works_scraper import scrape_dir_company

# # def main(input_file, output_file):
# #     # Read input Excel
# #     df = pd.read_excel(input_file)
# #     if 'Construction Company Name' not in df.columns:
# #         raise ValueError("Column 'Construction Company Name' not found in input file")

# #     company_list = df['Construction Company Name'].dropna().tolist()
# #     results = []

# #     # Initialize Chrome once
# #     chrome_options = Options()
# #     chrome_options.add_argument("--start-maximized")
# #     chrome_options.add_argument("--disable-extensions")
# #     chrome_options.add_argument("--disable-gpu")
# #     chrome_options.add_argument("--disable-infobars")
# #     chrome_options.add_argument("--no-sandbox")
# #     chrome_options.add_argument("--disable-dev-shm-usage")
# #     chrome_options.add_argument("--disable-software-rasterizer")  # Avoid software rasterization warnings
# #     chrome_options.add_argument("--log-level=3")  # Suppress most logs
# #     # chrome_options.add_argument("--headless")  # Optional: remove if you want to see browser
    
# #     driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
# #     wait = WebDriverWait(driver,4)

# #     # Loop through companies
  
# #     for idx, company in enumerate(company_list, 1):
# #         print(f"\n=== Scraping company {idx}/{len(company_list)}: {company} ===")
# #         try:
# #             # Run all scrapers
# #             data_cslb = scrape_cslb(company, driver, wait)
# #             data_bz = scrape_buildzoom(company, driver, wait)
# #             data_gj = scrape_growjo_company(company, driver, wait)
# #             data_dir = scrape_dir_company(company, driver, wait)

# #             # Merge results
# #             merged = {}
# #             for d in [data_cslb, data_bz, data_gj, data_dir]:
# #                 if d:
# #                     merged.update(d)

# #             merged['Construction Company Name'] = company
# #             results.append(merged)
# #             print(f"✅ Finished scraping: {company}")

# #         except Exception as e:
# #             print(f"❌ Error scraping {company}: {e}")
# #             continue

# #     driver.quit()

# #     # Organize data and save
# #     if results:
# #         final_df = pd.DataFrame(results)

# #         # Define preferred column order
# #         preferred_columns = [
# #             "Construction Company Name",
# #             "City",
# #             "Mailing Address",
# #             "Zip Code",
# #             "Phone",
# #             "CEO",
# #             "Email",
# #             "Website",
# #             "Start Date",
# #             "End Date",
# #             "Years in Business",
# #             "Business Type",
# #             "License Numbers",
# #             "License Types",
# #             "License Type",
# #             "Other Employees",
# #             "Officers",
# #             "Funding",
# #             "Industry",
# #             "Employees",
# #             "Revenue",
# #             "Growth %",
# #             "Person Name",
# #             "Title"
# #         ]

# #         # Keep only columns that exist AND are not completely empty
# #         non_empty_columns = [col for col in preferred_columns if col in final_df.columns and final_df[col].notna().any()]
# #         final_df = final_df[non_empty_columns]

# #         # Save to Excel
# #         final_df.to_excel(output_file, index=False)
# #         print(f"\n🎯 All companies scraped successfully. File saved: {output_file}")
# #     else:
# #         print("\n⚠️ No data scraped for any company.")

# # if __name__ == "__main__":
# #     # input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/client_file.xlsx"
# #     # input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/5 Construction Company Test List (2) (1) (2).xlsx"
# #     input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/client_updated_file.xlsx"
# #     output_file = "final_merged_output.xlsx"
# #     main(input_file, output_file)




# # import pandas as pd
# # from selenium import webdriver
# # from selenium.webdriver.chrome.service import Service
# # from selenium.webdriver.support.ui import WebDriverWait
# # from selenium.webdriver.chrome.options import Options
# # from webdriver_manager.chrome import ChromeDriverManager
# # import logging
# # from logging.handlers import RotatingFileHandler

# # # Import scrapers
# # from cslb_scraper import scrape_cslb
# # from buildzoom_scraper import scrape_buildzoom
# # from growjo_scraper import scrape_growjo_company
# # from public_works_scraper import scrape_dir_company

# # # -----------------------------
# # # Setup Centralized Logger
# # # -----------------------------
# # logger = logging.getLogger("Scraper_Pipeline")
# # logger.setLevel(logging.INFO)
# # handler = RotatingFileHandler("scraper_pipeline.log", maxBytes=5*1024*1024, backupCount=3)
# # formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
# # handler.setFormatter(formatter)
# # logger.addHandler(handler)

# # # -----------------------------
# # # Centralized Scraper Wrapper
# # # -----------------------------
# # def run_scraper(scraper_func, company, driver, wait, source_name):
# #     try:
# #         result = scraper_func(company, driver, wait)
# #         if result:
# #             logger.info(f"[{source_name}][Success] Scraped | Company: {company}")
# #         else:
# #             logger.warning(f"[{source_name}][Parse Warning] No data returned | Company: {company}")
# #         return result
# #     except Exception as e:
# #         logger.error(f"[{source_name}][Error] {e} | Company: {company}")
# #         print(f"❌ [{source_name}] Error scraping {company}: {e}")
# #         return {}

# # # -----------------------------
# # # Main Function
# # # -----------------------------
# # def main(input_file, output_file):
# #     # Read input Excel
# #     df = pd.read_excel(input_file)
# #     if 'Construction Company Name' not in df.columns:
# #         raise ValueError("Column 'Construction Company Name' not found in input file")

# #     company_list = df['Construction Company Name'].dropna().tolist()
# #     results = []

# #     # Initialize Chrome once
# #     chrome_options = Options()
# #     chrome_options.add_argument("--start-maximized")
# #     chrome_options.add_argument("--disable-extensions")
# #     chrome_options.add_argument("--disable-gpu")
# #     chrome_options.add_argument("--disable-infobars")
# #     chrome_options.add_argument("--no-sandbox")
# #     chrome_options.add_argument("--disable-dev-shm-usage")
# #     chrome_options.add_argument("--disable-software-rasterizer")
# #     chrome_options.add_argument("--log-level=3")
# #     chrome_options.add_argument("--headless")  # Optional

# #     driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
# #     wait = WebDriverWait(driver, 20)

# #     # Loop through companies
# #     for idx, company in enumerate(company_list, 1):
# #         print(f"\n=== Scraping company {idx}/{len(company_list)}: {company} ===")
# #         try:
# #             # Run all scrapers via centralized wrapper
# #             data_cslb = run_scraper(scrape_cslb, company, driver, wait, "CSLB")
# #             data_bz = run_scraper(scrape_buildzoom, company, driver, wait, "BuildZoom")
# #             data_gj = run_scraper(scrape_growjo_company, company, driver, wait, "Growjo")
# #             data_dir = run_scraper(scrape_dir_company, company, driver, wait, "DIR")

# #             # Merge results
# #             merged = {}
# #             for d in [data_cslb, data_bz, data_gj, data_dir]:
# #                 if d:
# #                     merged.update(d)

# #             merged['Construction Company Name'] = company
# #             results.append(merged)
# #             print(f"✅ Finished scraping: {company}")

# #         except Exception as e:
# #             logger.error(f"[Pipeline][Critical Error] {e} | Company: {company}")
# #             print(f"❌ Critical pipeline error scraping {company}: {e}")
# #             continue

# #     driver.quit()

# #     # Organize data and save
# #     if results:
# #         final_df = pd.DataFrame(results)

# #         # Define preferred column order
# #         preferred_columns = [
# #             "Construction Company Name",
# #             "City",
# #             "Mailing Address",
# #             "Zip Code",
# #             "Phone",
# #             "CEO",
# #             "Email",
# #             "Website",
# #             "Start Date",
# #             "End Date",
# #             "Years in Business",
# #             "Business Type",
# #             "License Numbers",
# #             "License Types",
# #             "License Type",
# #             "Other Employees",
# #             "Officers",
# #             "Funding",
# #             "Industry",
# #             "Employees",
# #             "Revenue",
# #             "Growth %",
# #             "Person Name",
# #             "Title"
# #         ]

# #         # Keep only columns that exist AND are not completely empty
# #         non_empty_columns = [col for col in preferred_columns if col in final_df.columns and final_df[col].notna().any()]
# #         final_df = final_df[non_empty_columns]

# #         # Save to Excel
# #         final_df.to_excel(output_file, index=False)
# #         print(f"\n🎯 All companies scraped successfully. File saved: {output_file}")
# #         logger.info(f"[Pipeline][Success] Scraping completed. File saved: {output_file}")
# #     else:
# #         print("\n⚠️ No data scraped for any company.")
# #         logger.warning("[Pipeline] No data scraped for any company.")

# # # -----------------------------
# # # Entry Point
# # # -----------------------------
# # if __name__ == "__main__":
# #     input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/client_updated_file.xlsx"
# #     output_file = "final_merged_output.xlsx"
# #     main(input_file, output_file)


# # Final main file code with per-company driver initialization
# # import pandas as pd
# # from selenium import webdriver
# # from selenium.webdriver.chrome.service import Service
# # from selenium.webdriver.support.ui import WebDriverWait
# # from selenium.webdriver.chrome.options import Options
# # from webdriver_manager.chrome import ChromeDriverManager
# # import logging
# # from logging.handlers import RotatingFileHandler

# # # Import scrapers
# # from cslb_scraper import scrape_cslb
# # from buildzoom_scraper import scrape_buildzoom
# # from growjo_scraper import scrape_growjo_company
# # from public_works_scraper import scrape_dir_company

# # # -----------------------------
# # # Setup Centralized Logger
# # # -----------------------------
# # logger = logging.getLogger("Scraper_Pipeline")
# # logger.setLevel(logging.INFO)
# # handler = RotatingFileHandler("scraper_pipeline.log", maxBytes=5*1024*1024, backupCount=3)
# # formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
# # handler.setFormatter(formatter)
# # logger.addHandler(handler)

# # # -----------------------------
# # # Centralized Scraper Wrapper
# # # -----------------------------
# # def run_scraper(scraper_func, company, driver, wait, source_name):
# #     try:
# #         result = scraper_func(company, driver, wait)
# #         if result:
# #             logger.info(f"[{source_name}][Success] Scraped | Company: {company}")
# #         else:
# #             logger.warning(f"[{source_name}][Parse Warning] No data returned | Company: {company}")
# #         return result
# #     except Exception as e:
# #         logger.error(f"[{source_name}][Error] {e} | Company: {company}")
# #         print(f"❌ [{source_name}] Error scraping {company}: {e}")
# #         return {}

# # # -----------------------------
# # # Main Function
# # # -----------------------------
# # def main(input_file, output_file):
# #     # Read input Excel
# #     df = pd.read_excel(input_file)
# #     if 'Construction Company Name' not in df.columns:
# #         raise ValueError("Column 'Construction Company Name' not found in input file")

# #     company_list = df['Construction Company Name'].dropna().tolist()
# #     results = []

# #     # Loop through companies
# #     for idx, company in enumerate(company_list, 1):
# #         print(f"\n=== Scraping company {idx}/{len(company_list)}: {company} ===")

# #         # -----------------------------
# #         # Initialize Chrome per company
# #         # -----------------------------
# #         chrome_options = Options()
# #         chrome_options.add_argument("--start-maximized")
# #         chrome_options.add_argument("--disable-extensions")
# #         chrome_options.add_argument("--disable-gpu")
# #         chrome_options.add_argument("--disable-infobars")
# #         chrome_options.add_argument("--no-sandbox")
# #         chrome_options.add_argument("--disable-dev-shm-usage")
# #         chrome_options.add_argument("--disable-software-rasterizer")
# #         chrome_options.add_argument("--log-level=3")
# #         chrome_options.add_argument("--headless")  # Optional

# #         driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
# #         wait = WebDriverWait(driver, 10)

# #         try:
# #             # Run all scrapers
# #             data_cslb = run_scraper(scrape_cslb, company, driver, wait, "CSLB")
# #             data_bz = run_scraper(scrape_buildzoom, company, driver, wait, "BuildZoom")
# #             data_gj = run_scraper(scrape_growjo_company, company, driver, wait, "Growjo")
# #             data_dir = run_scraper(scrape_dir_company, company, driver, wait, "DIR")

# #             # Merge results
# #             merged = {}
# #             for d in [data_cslb, data_bz, data_gj, data_dir]:
# #                 if d:
# #                     merged.update(d)

# #             merged['Construction Company Name'] = company
# #             results.append(merged)
# #             print(f"✅ Finished scraping: {company}")

# #         except Exception as e:
# #             logger.error(f"[Pipeline][Critical Error] {e} | Company: {company}")
# #             print(f"❌ Critical pipeline error scraping {company}: {e}")
# #         finally:
# #             driver.quit()  # Quit driver after scraping the company

# #     # -----------------------------
# #     # Save results
# #     # -----------------------------
# #     if results:
# #         final_df = pd.DataFrame(results)

# #         preferred_columns = [
# #             "Construction Company Name",
# #             "City",
# #             "Mailing Address",
# #             "Zip Code",
# #             "Phone",
# #             "CEO",
# #             "Email",
# #             "Website",
# #             "Start Date",
# #             "End Date",
# #             "Years in Business",
# #             "Business Type",
# #             "License Numbers",
# #             "License Types",
# #             "License Type",
# #             "Other Employees",
# #             "Officers",
# #             "Funding",
# #             "Industry",
# #             "Employees",
# #             "Revenue",
# #             "Growth %",
# #             "Person Name",
# #             "Title"
# #         ]

# #         non_empty_columns = [col for col in preferred_columns if col in final_df.columns and final_df[col].notna().any()]
# #         final_df = final_df[non_empty_columns]

# #         final_df.to_excel(output_file, index=False)
# #         print(f"\n🎯 All companies scraped successfully. File saved: {output_file}")
# #         logger.info(f"[Pipeline][Success] Scraping completed. File saved: {output_file}")
# #     else:
# #         print("\n⚠️ No data scraped for any company.")
# #         logger.warning("[Pipeline] No data scraped for any company.")

# # # -----------------------------
# # # Entry Point
# # # -----------------------------
# # if __name__ == "__main__":
# #     input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/client_updated_file.xlsx"
# #     output_file = "final_merged_output.xlsx"
# #     main(input_file, output_file)






# # accorduing to cleints format 


# import pandas as pd
# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.chrome.options import Options
# from webdriver_manager.chrome import ChromeDriverManager
# import logging
# from logging.handlers import RotatingFileHandler

# # Import scrapers
# from cslb_scraper import scrape_cslb
# from buildzoom_scraper import scrape_buildzoom
# from growjo_scraper import scrape_growjo_company
# from public_works_scraper import scrape_dir_company

# # -----------------------------
# # Setup Centralized Logger
# # -----------------------------
# logger = logging.getLogger("Scraper_Pipeline")
# logger.setLevel(logging.INFO)
# handler = RotatingFileHandler("scraper_pipeline.log", maxBytes=5*1024*1024, backupCount=3)
# formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
# handler.setFormatter(formatter)
# logger.addHandler(handler)

# # -----------------------------
# # Client Headers
# # -----------------------------
# CLIENT_HEADERS = [
#     "Construction Company Name",
#     "Mailing Address",
#     "City",
#     "Zip Code",
#     "CFO",
#     "President",
#     "RMO",
#     "RME",
#     "Email",
#     "Phone",
#     "Website",
#     "License Numbers",
#     "License Types",
#     "Business Type",
#     "Years in Business",
#     "Employees",
#     "Annual Revenue"
# ]

# # -----------------------------
# # Centralized Scraper Wrapper
# # -----------------------------
# def run_scraper(scraper_func, company, driver, wait, source_name):
#     try:
#         result = scraper_func(company, driver, wait)
#         if result:
#             logger.info(f"[{source_name}][Success] Scraped | Company: {company}")
#         else:
#             logger.warning(f"[{source_name}][Parse Warning] No data returned | Company: {company}")
#         return result
#     except Exception as e:
#         logger.error(f"[{source_name}][Error] {e} | Company: {company}")
#         print(f"❌ [{source_name}] Error scraping {company}: {e}")
#         return {}

# # -----------------------------
# # Map merged data to client format
# # -----------------------------
# def map_to_client_format(merged_data, company_name):
#     """
#     Map all scraped data to client headers.
#     If a field is missing, fill with empty string.
#     """
#     mapped = {header: merged_data.get(header, "") for header in CLIENT_HEADERS}
#     mapped["Construction Company Name"] = company_name  # Ensure company name is always correct
#     return mapped

# # -----------------------------
# # Main Function
# # -----------------------------
# def main(input_file, output_file):
#     # Read input Excel
#     df = pd.read_excel(input_file)
#     if 'Construction Company Name' not in df.columns:
#         raise ValueError("Column 'Construction Company Name' not found in input file")

#     company_list = df['Construction Company Name'].dropna().tolist()
#     results = []

#     # Loop through companies
#     for idx, company in enumerate(company_list, 1):
#         print(f"\n=== Scraping company {idx}/{len(company_list)}: {company} ===")

#         # Initialize Chrome per company
#         chrome_options = Options()
#         chrome_options.add_argument("--start-maximized")
#         chrome_options.add_argument("--disable-extensions")
#         chrome_options.add_argument("--disable-gpu")
#         chrome_options.add_argument("--disable-infobars")
#         chrome_options.add_argument("--no-sandbox")
#         chrome_options.add_argument("--disable-dev-shm-usage")
#         chrome_options.add_argument("--disable-software-rasterizer")
#         chrome_options.add_argument("--log-level=3")
#         chrome_options.add_argument("--headless")  # Optional

#         driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
#         wait = WebDriverWait(driver, 10)

#         try:
#             # Run all scrapers
#             data_cslb = run_scraper(scrape_cslb, company, driver, wait, "CSLB")
#             data_bz = run_scraper(scrape_buildzoom, company, driver, wait, "BuildZoom")
#             data_gj = run_scraper(scrape_growjo_company, company, driver, wait, "Growjo")
#             data_dir = run_scraper(scrape_dir_company, company, driver, wait, "DIR")

#             # Merge results
#             merged = {}
#             for d in [data_cslb, data_bz, data_gj, data_dir]:
#                 if d:
#                     merged.update(d)

#             # Map to client headers
#             final_row = map_to_client_format(merged, company)
#             results.append(final_row)
#             print(f"✅ Finished scraping: {company}")

#         except Exception as e:
#             logger.error(f"[Pipeline][Critical Error] {e} | Company: {company}")
#             print(f"❌ Critical pipeline error scraping {company}: {e}")
#         finally:
#             driver.quit()  # Quit driver after scraping the company

#     # Save results
#     if results:
#         final_df = pd.DataFrame(results)
#         final_df = final_df[CLIENT_HEADERS]  # Ensure correct column order
#         final_df.to_excel(output_file, index=False)
#         print(f"\n🎯 All companies scraped successfully. File saved: {output_file}")
#         logger.info(f"[Pipeline][Success] Scraping completed. File saved: {output_file}")
#     else:
#         print("\n⚠️ No data scraped for any company.")
#         logger.warning("[Pipeline] No data scraped for any company.")

# # -----------------------------
# # Entry Point
# # -----------------------------
# if __name__ == "__main__":
#     input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/client_updated_file.xlsx"
#     output_file = "final_merged_output.xlsx"
#     main(input_file, output_file)











import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import logging
from logging.handlers import RotatingFileHandler

# Import scrapers
from cslb_scraper import scrape_cslb
from buildzoom_scraper import scrape_buildzoom
from growjo_scraper import scrape_growjo_company
from public_works_scraper import scrape_dir_company

# -----------------------------
# Setup Centralized Logger
# -----------------------------
logger = logging.getLogger("Scraper_Pipeline")
logger.setLevel(logging.INFO)
handler = RotatingFileHandler("scraper_pipeline.log", maxBytes=5*1024*1024, backupCount=3)
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

# -----------------------------
# Client Headers
# -----------------------------
CLIENT_HEADERS = [
    "Construction Company Name",
    "Mailing Address",
    "City",
    "Zip Code",
    "CFO",
    "President",
    "RMO",
    "RME",
    "Email",
    "Phone",
    "Website",
    "License Numbers",
    "License Types",
    "Business Type",
    "Years in Business",
    "Employees",
    "Revenue",
]

# -----------------------------
# Centralized Scraper Wrapper
# -----------------------------
def run_scraper(scraper_func, company, driver, wait, source_name):
    try:
        result = scraper_func(company, driver, wait)
        if result:
            logger.info(f"[{source_name}][Success] Scraped | Company: {company}")
        else:
            logger.warning(f"[{source_name}][Parse Warning] No data returned | Company: {company}")
        return result
    except Exception as e:
        logger.error(f"[{source_name}][Error] {e} | Company: {company}")
        print(f"❌ [{source_name}] Error scraping {company}: {e}")
        return {}

# -----------------------------
# Map merged data to client format
# -----------------------------
def map_to_client_format(merged_data, company_name):
    """
    Map all scraped data to client headers.
    If a field is missing, fill with empty string.
    """
    mapped = {header: merged_data.get(header, "") for header in CLIENT_HEADERS}
    mapped["Construction Company Name"] = company_name  # Ensure company name is always correct
    return mapped

# -----------------------------
# Main Function
# -----------------------------
def main(input_file, output_file):
    # Read input Excel
    df = pd.read_excel(input_file)
    if 'Construction Company Name' not in df.columns:
        raise ValueError("Column 'Construction Company Name' not found in input file")

    company_list = df['Construction Company Name'].dropna().tolist()
    results = []

    # -----------------------------
    # Batch configuration
    # -----------------------------
    BATCH_SIZE = 100  # Adjustable based on testing
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-software-rasterizer")
    chrome_options.add_argument("--log-level=3")
    chrome_options.add_argument("--headless")  # Optional

    # -----------------------------
    # Process companies in batches
    # -----------------------------
    for batch_start in range(0, len(company_list), BATCH_SIZE):
        batch_companies = company_list[batch_start : batch_start + BATCH_SIZE]
        print(f"\n=== Processing batch {batch_start//BATCH_SIZE + 1} | Companies {batch_start + 1} to {batch_start + len(batch_companies)} ===")

        # Initialize Chrome driver for this batch
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
        wait = WebDriverWait(driver, 15)

        for idx, company in enumerate(batch_companies, batch_start + 1):
            print(f"\n--- Scraping company {idx}/{len(company_list)}: {company} ---")

            try:
                # Run all scrapers
                data_cslb = run_scraper(scrape_cslb, company, driver, wait, "CSLB")
                data_bz = run_scraper(scrape_buildzoom, company, driver, wait, "BuildZoom")
                data_gj = run_scraper(scrape_growjo_company, company, driver, wait, "Growjo")
                data_dir = run_scraper(scrape_dir_company, company, driver, wait, "DIR")

                # Merge results
                merged = {}
                for d in [data_cslb, data_bz, data_gj, data_dir]:
                    if d:
                        merged.update(d)

                # Map to client headers
                final_row = map_to_client_format(merged, company)
                results.append(final_row)
                print(f"✅ Finished scraping: {company}")

            except Exception as e:
                logger.error(f"[Pipeline][Error] {e} | Company: {company}")
                print(f"❌ Error scraping {company}: {e}")
                continue  # Skip failed company

        # Quit driver after batch
        driver.quit()

    # -----------------------------
    # Save results
    # -----------------------------
    if results:
        final_df = pd.DataFrame(results)
        final_df = final_df[CLIENT_HEADERS]  # Ensure correct column order
        final_df.to_excel(output_file, index=False)
        print(f"\n🎯 All companies scraped successfully. File saved: {output_file}")
        logger.info(f"[Pipeline][Success] Scraping completed. File saved: {output_file}")
    else:
        print("\n⚠️ No data scraped for any company.")
        logger.warning("[Pipeline] No data scraped for any company.")

# -----------------------------
# Entry Point
# -----------------------------
if __name__ == "__main__":
    input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/client_updated_file.xlsx"
    output_file = "final_merged_output.xlsx"
    main(input_file, output_file)
