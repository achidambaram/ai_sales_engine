# scraper/proxy_loader.py

from pathlib import Path
import httpx
import asyncio

PROXY_FILE = Path(__file__).parent / "proxies.txt"
PROXYSCRAPE_URL = "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=3000&country=all&ssl=all&anonymity=elite"
TEST_URL = "https://www.cloudflare.com/cdn-cgi/trace"  # Use a lightweight endpoint for validation
TIMEOUT = 5
VALIDATION_LIMIT = 200  # Only test the first 200 proxies for speed


def fetch_from_proxyscrape():
    print("🌐 Fetching fresh proxies from ProxyScrape...")
    try:
        response = httpx.get(PROXYSCRAPE_URL, timeout=10)
        response.raise_for_status()
        proxy_list = [line.strip() for line in response.text.splitlines() if line.strip()]
        print(f"📅 Retrieved {len(proxy_list)} proxies from ProxyScrape.")
        return proxy_list
    except Exception as e:
        print(f"❌ Failed to fetch proxies: {e}")
        return []


def save_proxies_to_file(proxies):
    with open(PROXY_FILE, "w") as f:
        f.write("\n".join(proxies))
    print(f"💾 Saved {len(proxies)} proxies to proxies.txt")


def load_local_proxies():
    if not PROXY_FILE.exists():
        print("⚠️ proxies.txt not found.")
        return []
    with open(PROXY_FILE, "r") as f:
        return [line.strip() for line in f if line.strip()]


async def is_proxy_working(proxy):
    try:
        async with httpx.AsyncClient(proxies=f"http://{proxy}", timeout=TIMEOUT, follow_redirects=True) as client:
            r = await client.get(TEST_URL)
            return r.status_code == 200
    except:
        return False


async def validate_proxies(proxy_list):
    to_validate = proxy_list[:VALIDATION_LIMIT]
    print(f"🔍 Validating top {len(to_validate)} proxies...")
    tasks = [is_proxy_working(proxy) for proxy in to_validate]
    results = await asyncio.gather(*tasks)
    working = [proxy for proxy, ok in zip(to_validate, results) if ok]
    print(f"✅ {len(working)} proxies are working.")
    return working


async def fetch_proxies():
    proxies = fetch_from_proxyscrape()
    if not proxies:
        print("⚠️ Falling back to proxies.txt")
        proxies = load_local_proxies()

    if not proxies:
        raise RuntimeError("No proxies available.")

    working_proxies = await validate_proxies(proxies)

    if working_proxies:
        save_proxies_to_file(working_proxies)
    else:
        print("❌ No working proxies found.")

    return working_proxies
