# scraper/proxy_loader.py
from pathlib import Path
import httpx
import asyncio

PROXY_FILE = Path(__file__).parent / "proxies.txt"
TEST_URL = "https://www.linkedin.com"
TIMEOUT = 5

def load_raw_proxies():
    if not PROXY_FILE.exists():
        print("⚠️ No proxy file found.")
        return []
    with open(PROXY_FILE, "r") as f:
        return [line.strip() for line in f if line.strip()]

async def is_proxy_working(proxy):
    try:
        async with httpx.AsyncClient(proxies=proxy, timeout=TIMEOUT, follow_redirects=True) as client:
            response = await client.get(TEST_URL)
            return response.status_code == 200
    except:
        return False

async def filter_proxies(raw_proxies):
    tasks = [is_proxy_working(f"http://{proxy}") for proxy in raw_proxies]
    results = await asyncio.gather(*tasks)
    return [proxy for proxy, success in zip(raw_proxies, results) if success]

def fetch_proxies():
    raw_proxies = load_raw_proxies()
    print(f"🔍 Loaded {len(raw_proxies)} raw proxies. Validating...")
    working = asyncio.run(filter_proxies(raw_proxies))
    print(f"✅ {len(working)} proxies validated successfully.")
    return working
