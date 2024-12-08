# backup for zone_retriever.py
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
from webdriver_manager.firefox import GeckoDriverManager
import json
from bs4 import BeautifulSoup

# Set up Firefox options
options = Options()
options.add_argument("--headless")  # Run in headless mode

# Use GeckoDriverManager to auto-download GeckoDriver
service = Service(GeckoDriverManager().install())
# Initialize Firefox WebDriver
driver = webdriver.Firefox(service=service, options=options)

try:
    # Open the SF Planning GIS website
    driver.get("https://sfplanninggis.org/pim/")

    # Locate the address input field and enter an address
    address_input = driver.find_element(By.XPATH, '//*[@id="addressInput"]')  # Adjust XPath if needed
    address_input.send_keys("842 California ST")
    address_input.send_keys(Keys.RETURN)

    # Wait for the page to load (adjust sleep time as necessary)
    time.sleep(2)

    # # Locate the Zoning Information content
    zoning_section = driver.find_element(By.XPATH, '//div[contains(@class, "Report_DynamicContent_Zoning")]//div[@class="content_Left"]//div[@class="content_Content"]')
    soup = BeautifulSoup(zoning_section.get_attribute("outerHTML"), "html.parser")

    # Create a dictionary to store the data
    result = {}

    # Zoning Districts
    zoning_districts = [item.get_text(strip=True) for item in soup.select('#ZoningDistricts div a')]
    result['Zoning Districts'] = zoning_districts

    # Height & Bulk Districts
    height_districts = [item.get_text(strip=True) for item in soup.select('#HeightDistricts div a')]
    result['Height & Bulk Districts'] = height_districts

    # Special Use Districts
    special_use_districts = [item.get_text(strip=True) for item in soup.select('#SUDs div a span')]
    result['Special Use Districts'] = special_use_districts

    # Convert the result to JSON
    json_result = json.dumps(result, indent=4)
    print(json_result)

finally:
    # Close the browser
    driver.quit()