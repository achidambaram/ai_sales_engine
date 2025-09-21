from fastapi import FastAPI, HTTPException, UploadFile, File, Response
from pydantic import BaseModel
from playwright.sync_api import sync_playwright, TimeoutError
import random
import time
import asyncio
import threading
from scraper.proxy_loader import fetch_proxies
from pathlib import Path
from typing import List
import csv
from io import StringIO

app = FastAPI()

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Mozilla/5.0 (X11; Linux x86_64)"
]

MAX_RETRIES = 3
PROXY_REFRESH_INTERVAL = 600  # every 10 minutes
PROXY_FILE_PATH = Path(__file__).parent / "proxies.txt"
PROXY_POOL = []

# Persist good proxies
def save_working_proxy(proxy):
    if not proxy:
        return
    if PROXY_FILE_PATH.exists():
        with open(PROXY_FILE_PATH, "r") as f:
            existing = set(line.strip() for line in f if line.strip())
    else:
        existing = set()
    if proxy not in existing:
        with open(PROXY_FILE_PATH, "a") as f:
            f.write(proxy + "\n")

# Refresh proxy pool periodically
def start_proxy_refresher():
    async def refresh():
        global PROXY_POOL
        while True:
            try:
                proxies = await fetch_proxies()
                if proxies:
                    PROXY_POOL = proxies
                    print(f"🔄 Refreshed {len(PROXY_POOL)} proxies")
            except Exception as e:
                print(f"⚠️ Proxy refresh error: {e}")
            await asyncio.sleep(PROXY_REFRESH_INTERVAL)

    threading.Thread(target=lambda: asyncio.run(refresh()), daemon=True).start()

# Initial load
@app.on_event("startup")
async def load_proxies_on_startup():
    global PROXY_POOL
    PROXY_POOL = await fetch_proxies()
    start_proxy_refresher()


def parse_proxy(proxy_str):
    # Format: username:password@ip:port or ip:port
    if '@' in proxy_str:
        creds, address = proxy_str.split('@')
        username, password = creds.split(':')
        host, port = address.split(':')
        return {
            "server": f"http://{host}:{port}",
            "username": username,
            "password": password
        }
    else:
        return {"server": f"http://{proxy_str}"}

def scrape_public_profile(url):
    for attempt in range(1, MAX_RETRIES + 1):
        raw_proxy = random.choice(PROXY_POOL) if PROXY_POOL else None
        proxy = parse_proxy(raw_proxy) if raw_proxy else None
        user_agent = random.choice(USER_AGENTS)
        delay = random.uniform(2.5, 5.0)

        print(f"🧪 Attempt {attempt}/{MAX_RETRIES}: {url} via proxy {raw_proxy or 'NO PROXY'}")

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(
                    user_agent=user_agent,
                    locale="en-US",
                    viewport={"width": 1280, "height": 720},
                    timezone_id="America/New_York",
                    proxy=proxy if proxy else None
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

                save_working_proxy(raw_proxy)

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

class ScrapeRequest(BaseModel):
    url: str

class BatchScrapeRequest(BaseModel):
    urls: List[str]

@app.post("/scrape")
def scrape_endpoint(payload: ScrapeRequest):
    if not payload.url.startswith("https://www.linkedin.com/in/"):
        raise HTTPException(status_code=400, detail="Invalid LinkedIn profile URL")
    return scrape_public_profile(payload.url)

@app.post("/scrape/batch")
def batch_scrape_endpoint(payload: BatchScrapeRequest):
    results = []
    for url in payload.urls:
        if url.startswith("https://www.linkedin.com/in/"):
            result = scrape_public_profile(url)
            results.append(result)
        else:
            results.append({
                "name": "",
                "headline": "",
                "linkedin": url,
                "error": "Invalid LinkedIn URL"
            })
    return results

@app.post("/scrape/upload-csv")
def scrape_from_csv(file: UploadFile = File(...)):
    contents = file.file.read().decode("utf-8")
    reader = csv.reader(StringIO(contents))
    urls = [row[0] for row in reader if row and row[0].startswith("https://www.linkedin.com/in/")]
    if not urls:
        raise HTTPException(status_code=400, detail="No valid LinkedIn profile URLs found in CSV")
    results = [scrape_public_profile(url) for url in urls]
    return results

@app.post("/scrape/download-csv")
def download_scraped_csv(file: UploadFile = File(...)):
    contents = file.file.read().decode("utf-8")
    reader = csv.reader(StringIO(contents))
    urls = [row[0] for row in reader if row and row[0].startswith("https://www.linkedin.com/in/")]
    if not urls:
        raise HTTPException(status_code=400, detail="No valid LinkedIn profile URLs found in CSV")
    results = [scrape_public_profile(url) for url in urls]

    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=["name", "headline", "linkedin"])
    writer.writeheader()
    writer.writerows(results)

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=scraped_results.csv"}
    )
