#Final main file code 

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from cslb_scraper import scrape_cslb
from buildzoom_scraper import scrape_buildzoom
from growjo_scraper import scrape_growjo_company
from public_works_scraper import scrape_dir_company

def main(input_file, output_file):
    # Read input Excel
    df = pd.read_excel(input_file)
    if 'Construction Company Name' not in df.columns:
        raise ValueError("Column 'Construction Company Name' not found in input file")

    company_list = df['Construction Company Name'].dropna().tolist()
    results = []

    # Initialize Chrome once
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # chrome_options.add_argument("--headless")  # Optional: remove if you want to see browser

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    wait = WebDriverWait(driver, 2)

    # Loop through companies
  
    for idx, company in enumerate(company_list, 1):
        print(f"\n=== Scraping company {idx}/{len(company_list)}: {company} ===")
        try:
            # Run all scrapers
            data_cslb = scrape_cslb(company, driver, wait)
            data_bz = scrape_buildzoom(company, driver, wait)
            data_gj = scrape_growjo_company(company, driver, wait)
            data_dir = scrape_dir_company(company, driver, wait)

            # Merge results
            merged = {}
            for d in [data_cslb, data_bz, data_gj, data_dir]:
                if d:
                    merged.update(d)

            merged['Construction Company Name'] = company
            results.append(merged)
            print(f"✅ Finished scraping: {company}")

        except Exception as e:
            print(f"❌ Error scraping {company}: {e}")
            continue

    driver.quit()

    # Organize data and save
    if results:
        final_df = pd.DataFrame(results)

        # Define preferred column order
        preferred_columns = [
            "Construction Company Name",
            "City",
            "Mailing Address",
            "Zip Code",
            "Phone",
            "CEO",
            "Email",
            "Website",
            "Start Date",
            "End Date",
            "Years in Business",
            "Business Type",
            "License Numbers",
            "License Types",
            "License Type",
            "Other Employees",
            "Officers",
            "Funding",
            "Industry",
            "Employees",
            "Revenue",
            "Growth %",
            "Person Name",
            "Title"
        ]

        # Keep only columns that exist AND are not completely empty
        non_empty_columns = [col for col in preferred_columns if col in final_df.columns and final_df[col].notna().any()]
        final_df = final_df[non_empty_columns]

        # Save to Excel
        final_df.to_excel(output_file, index=False)
        print(f"\n🎯 All companies scraped successfully. File saved: {output_file}")
    else:
        print("\n⚠️ No data scraped for any company.")

if __name__ == "__main__":
    # input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/client_file.xlsx"
    input_file = "/Users/Admin/Projects/construction_company-scraper/src/scrapers/5 Construction Company Test List (2) (1) (2).xlsx"
    output_file = "final_merged_output.xlsx"
    main(input_file, output_file)
