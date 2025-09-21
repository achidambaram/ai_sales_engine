import requests

PROXY_API_URL = "https://api.proxyscrape.com/v4/free-proxy-list/get?request=displayproxies&proxy_format=protocolipport&format=text"

def fetch_proxies():
    try:
        response = requests.get(PROXY_API_URL)
        response.raise_for_status()
        return [line.strip() for line in response.text.splitlines() if line.strip()]
    except Exception as e:
        print("⚠️ Failed to fetch proxies:", e)
        return []
