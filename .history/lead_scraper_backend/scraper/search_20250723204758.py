# scraper/search.py
import requests
from bs4 import BeautifulSoup
import urllib.parse

def search_linkedin_profiles(company, role):
    query = f"{role} {company} site:linkedin.com/in"
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.post(url, headers=headers, timeout=10)
    soup = BeautifulSoup(resp.text, "html.parser")

    links = set()
    for a in soup.find_all("a", href=True):
        if "linkedin.com/in/" in a["href"]:
            links.add(a["href"])
    return list(links)
