from playwright.sync_api import sync_playwright, TimeoutError
import random
import time
from pathlib import Path

# Load proxy list from file
def load_proxies():
    file_path = Path(__file__).parent / "proxies.txt"
    if not file_path.exists():
        raise FileNotFoundError("proxies.txt not found in scraper directory.")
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
    for attempt in range(1, MAX_RETRIES + 1):
        proxy = random.choice(PROXY_POOL)
        user_agent = random.choice(USER_AGENTS)
        delay = random.uniform(2.5, 5.0)

        print(f"🧪 Attempt {attempt}/{MAX_RETRIES}: {url} via proxy {proxy}")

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

                # Inject stealth-like JavaScript to hide automation
                page.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    window.chrome = { runtime: {} };
                    Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3] });
                    Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
                """)

                page.goto(url, timeout=60000)
                time.sleep(delay)

                # Check if we've hit a LinkedIn security page
                if any(keyword in page.url for keyword in ["captcha", "security-check", "checkpoint", "challenge"]):
                    raise Exception("⚠️ CAPTCHA or security page triggered.")

                # Attempt to extract profile info
                try:
                    name = page.locator("h1").inner_text(timeout=5000).strip()
                except TimeoutError:
                    name = "Unknown"

                try:
                    headline = page.locator('div.text-body-medium.break-words').first.inner_text(timeout=5000).strip()
                except TimeoutError:
                    headline = ""

                context.close()
                browser.close()

                return {
                    "name": name,
                    "headline": headline,
                    "linkedin": url
                }

        except Exception as e:
            print(f"❌ Failed attempt {attempt}: {e}")
            time.sleep(2)

    # If all retries fail
    print(f"⛔ All retries failed for: {url}")
    return {
        "name": "Unknown",
        "headline": "",
        "linkedin": url
    }
