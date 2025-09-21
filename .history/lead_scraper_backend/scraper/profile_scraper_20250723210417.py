from playwright.sync_api import sync_playwright
import random
import time
from pathlib import Path

# Load proxy list from file
def load_proxies():
    file_path = Path(__file__).parent / "proxies.txt"
    with open(file_path, "r") as f:
        return [line.strip() for line in f if line.strip()]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Mozilla/5.0 (X11; Linux x86_64)"
]

MAX_RETRIES = 3
PROXY_POOL = load_proxies()

def scrape_public_profile(url):
    for attempt in range(MAX_RETRIES):
        proxy = random.choice(PROXY_POOL)
        user_agent = random.choice(USER_AGENTS)
        delay = random.uniform(2, 5)

        print(f"🧪 Attempt {attempt+1}: {url} via {proxy}")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = None
            try:
                context = browser.new_context(
                    user_agent=user_agent,
                    locale="en-US",
                    viewport={"width": 1280, "height": 720},
                    timezone_id="America/New_York",
                    proxy={"server": proxy} if proxy else None
                )

                page = context.new_page()

                # Inject stealth-like JS to bypass detection
                page.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    window.chrome = { runtime: {} };
                    Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3] });
                    Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
                """)

                page.goto(url, timeout=60000)
                time.sleep(delay)

                # CAPTCHA detection
                if "captcha" in page.url or "security-check" in page.url or "challenge" in page.url:
                    raise Exception("⚠️ CAPTCHA page detected")

                name = page.locator("h1").inner_text(timeout=5000).strip()
                headline = page.locator('div.text-body-medium.break-words').first.inner_text(timeout=5000).strip()

                context.close()
                browser.close()
                return {
                    "name": name,
                    "headline": headline,
                    "linkedin": url
                }

            except Exception as e:
                print(f"❌ Failed attempt {attempt+1}: {e}")
                if context:
                    context.close()
                browser.close()
                time.sleep(2)

    # If all retries fail
    return {
        "name": "Unknown",
        "headline": "",
        "linkedin": url
    }
