from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()
SBR_WEBDRIVER = os.getenv("SBR_WEBDRIVER")

def scrape_website(website):
    print("Launching local ChromeDriver...")
    options = Options()
    # Uncomment the next line to run Chrome headless
    # options.add_argument("--headless")

    # Use Service to pass the ChromeDriver path
    service = Service(executable_path=SBR_WEBDRIVER)
    driver = webdriver.Chrome(service=service, options=options)

    try:
        driver.get(website)
        print("Waiting captcha to solve...")
        # This might fail if the site doesn't support this CDP command
        try:
            solve_res = driver.execute_cdp_cmd(
                "Captcha.waitForSolve",
                {"detectTimeout": 10000},
            )
            print("Captcha solve status:", solve_res.get("status"))
        except Exception:
            print("No Captcha command executed or not supported.")

        print("Navigated! Scraping page content...")
        html = driver.page_source
        return html
    finally:
        driver.quit()

def extract_body_content(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    body_content = soup.body
    if body_content:
        return str(body_content)
    return ""

def clean_body_content(body_content):
    soup = BeautifulSoup(body_content, "html.parser")

    for script_or_style in soup(["script", "style"]):
        script_or_style.extract()

    cleaned_content = soup.get_text(separator="\n")
    cleaned_content = "\n".join(
        line.strip() for line in cleaned_content.splitlines() if line.strip()
    )

    return cleaned_content

def split_dom_content(dom_content, max_length=6000):
    return [dom_content[i: i + max_length] for i in range(0, len(dom_content), max_length)]
