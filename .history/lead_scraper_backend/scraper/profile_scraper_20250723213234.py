from playwright.sync_api import sync_playwright, TimeoutError
import random
import time
import asyncio
from scraper.proxy_loader import fetch_proxies  # Modular proxy loader

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Mozilla/5.0 (X11; Linux x86_64)"
]

MAX_RETRIES = 3

# ✅ Synchronously load proxies at startup using asyncio.run
PROXY_POOL = asyncio.run(fetch_proxies())

def scrape_public_profile(url):
    for attempt in range(1, MAX_RETRIES + 1):
        proxy = random.choice(PROXY_POOL) if PROXY_POOL else None
        user_agent = random.choice(USER_AGENTS)
        delay = random.uniform(2.5, 5.0)

        print(f"🧪 Attempt {attempt}/{MAX_RETRIES}: {url} via proxy {proxy or 'NO PROXY'}")

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(
                    user_agent=user_agent,
                    locale="en-US",
                    viewport={"width": 1280, "height": 720},
                    timezone_id="America/New_York",
                    proxy={"server": proxy} if proxy else None
                )
                page = context.new_page()

                # Inject stealth-like JS
                page.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    window.chrome = { runtime: {} };
                    Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3] });
                    Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
                """)

                page.goto(url, timeout=60000)
                time.sleep(delay)

                # Block or CAPTCHA detection
                if any(x in page.url for x in ["captcha", "checkpoint", "challenge", "security-check"]):
                    raise Exception("⚠️ CAPTCHA or block page detected")

                # Scrape
                try:
                    name = page.locator("h1").inner_text(timeout=5000).strip()
                except TimeoutError:
                    name = "Unknown"

                try:
                    headline = page.locator("div.text-body-medium.break-words").first.inner_text(timeout=5000).strip()
                except TimeoutError:
                    headline = ""

                return {
                    "name": name,
                    "headline": headline,
                    "linkedin": url
                }

        except Exception as e:
            print(f"❌ Attempt {attempt} failed: {e}")
            time.sleep(2)

        finally:
            try:
                context.close()
                browser.close()
            except:
                pass

    print(f"⛔ All {MAX_RETRIES} attempts failed for: {url}")
    return {
        "name": "Unknown",
        "headline": "",
        "linkedin": url
    }
