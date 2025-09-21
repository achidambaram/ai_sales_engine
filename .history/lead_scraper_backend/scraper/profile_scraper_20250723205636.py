# scraper/profile_scraper.py
from playwright.sync_api import sync_playwright
import random, time

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Mozilla/5.0 (X11; Linux x86_64)"
]

PROXY_POOL = [
    "http://user:pass@proxy1.example.com:8000",
    "http://user:pass@proxy2.example.com:8000",
    "http://proxy3.example.com:8000",  # No auth example
]

def scrape_public_profile(url):
    proxy = random.choice(PROXY_POOL)
    user_agent = random.choice(USER_AGENTS)
    delay = random.uniform(1.5, 4.0)

    print(f"🔍 Scraping {url} using proxy {proxy} and UA {user_agent}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = None
        try:
            context = browser.new_context(
                user_agent=user_agent,
                proxy={"server": proxy} if proxy else None,
                locale="en-US"
            )
            page = context.new_page()
            page.goto(url, timeout=60000)
            time.sleep(delay)

            name = page.locator("h1").inner_text(timeout=5000).strip()
            headline = page.locator('div.text-body-medium.break-words').first.inner_text(timeout=5000).strip()

        except Exception as e:
            print(f"❌ Scraping failed for {url}: {e}")
            name, headline = "Unknown", ""
        finally:
            if context:
                context.close()
            browser.close()

        return {
            "name": name,
            "headline": headline,
            "linkedin": url
        }
