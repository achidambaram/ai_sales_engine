# scraper/profile_scraper.py
from playwright.sync_api import sync_playwright
import random, time

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Mozilla/5.0 (X11; Linux x86_64)"
]

def scrape_public_profile(url, proxy=None):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            proxy={"server": proxy} if proxy else None
        )
        page = context.new_page()
        page.goto(url, timeout=60000)
        time.sleep(2)

        try:
            name = page.locator("h1").inner_text()
        except:
            name = "Unknown"

        try:
            headline = page.locator('div.text-body-medium.break-words').first.inner_text()
        except:
            headline = ""

        browser.close()
        return {
            "name": name.strip(),
            "headline": headline.strip(),
            "linkedin": url
        }
