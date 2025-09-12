import logging
import os
from dotenv import load_dotenv
from scraper import run_all_scrapers

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("scraper.log"),
        logging.StreamHandler()
    ]
)

def main():
    logging.info("Starting scraper pipeline...")

    # Example: run scrapers for one test company
    company_name = "Sample Construction Inc"
    results = run_all_scrapers(company_name)

    logging.info(f"Scraping finished for {company_name}")
    logging.info(f"Results: {results}")

if __name__ == "__main__":
    main()
