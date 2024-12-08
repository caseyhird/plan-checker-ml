from pydantic import BaseModel
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
from webdriver_manager.firefox import GeckoDriverManager
import json
from bs4 import BeautifulSoup
import os

class ZoneInfo(BaseModel):
    zoning_district: str # enum?
    height_bulk_district: str
    special_use_districts: list[str]

class ZoneRetriever:
    def __init__(self, address: str):
        self.address = address
        
    def get_zoning_info(self) -> ZoneInfo:
        # Set up Firefox options
        options = Options()
        options.add_argument("--headless")  # Run in headless mode

        # Use GeckoDriverManager to auto-download GeckoDriver
        service = Service(GeckoDriverManager().install())
        # Initialize Firefox WebDriver
        driver = webdriver.Firefox(service=service, options=options)

        result = {}

        try:
            # Open the SF Planning GIS website
            driver.get(os.getenv("SF_PLANNING_GIS_URL"))

            # Locate the address input field and enter an address
            address_input = driver.find_element(By.XPATH, '//*[@id="addressInput"]')  # Adjust XPath if needed
            address_input.send_keys(self.address)
            address_input.send_keys(Keys.RETURN)

            # Wait for the page to load 
            time.sleep(2)

            # Locate the Zoning Information content
            zoning_section = driver.find_element(By.XPATH, '//div[contains(@class, "Report_DynamicContent_Zoning")]//div[@class="content_Left"]//div[@class="content_Content"]')
            soup = BeautifulSoup(zoning_section.get_attribute("outerHTML"), "html.parser")

            # Zoning Districts
            zoning_districts = [item.get_text(strip=True) for item in soup.select('#ZoningDistricts div a')]
            result['Zoning Districts'] = zoning_districts

            # Height & Bulk Districts
            height_districts = [item.get_text(strip=True) for item in soup.select('#HeightDistricts div a')]
            result['Height & Bulk Districts'] = height_districts

            # Special Use Districts
            special_use_districts = [item.get_text(strip=True) for item in soup.select('#SUDs div a span')]
            result['Special Use Districts'] = special_use_districts

        finally:
            # Close the browser
            driver.quit()

        return ZoneInfo(**result)

