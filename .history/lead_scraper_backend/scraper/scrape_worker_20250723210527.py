# scraper/scrape_worker.py
from celery import Celery
from scraper.profile_scraper import scrape_public_profile

app = Celery("scraper", broker="redis://localhost:6379/0")

@app.task
def scrape_profile_task(url):
    return scrape_public_profile(url)
