from pathlib import Path

def fetch_proxies():
    proxy_file = Path(__file__).parent / "proxies.txt"
    if not proxy_file.exists():
        print("⚠️ No proxy file found. Running without proxies.")
        return []
    with proxy_file.open("r") as f:
        return [line.strip() for line in f if line.strip()]
