# main.py
from fastapi import FastAPI, Request
from pydantic import BaseModel
from scraper.search import search_linkedin_profiles
from scraper.profile_scraper import scrape_public_profile
from scraper.email_predictor import predict_email
from storage.cache import get_cached, save_lead
from fastapi.responses import StreamingResponse
import csv
from io import StringIO
import cursor

app = FastAPI()

class LeadRequest(BaseModel):
    company: str
    domain: str
    roles: list[str]

@app.post("/scrape")
def scrape_leads(req: LeadRequest):
    results = []
    for role in req.roles:
        urls = search_linkedin_profiles(req.company, role)
        for url in urls:
            cached = get_cached(url)
            if cached:
                results.append(cached)
                continue
            lead = scrape_public_profile(url)
            email = predict_email(lead["name"], req.domain)
            lead["email"] = email
            save_lead(lead)
            results.append(lead)
    return {"leads": results}

@app.get("/export-csv")
def export_csv():
    cursor.execute("SELECT name, headline, email, linkedin FROM leads")
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Headline", "Email", "LinkedIn"])
    for row in cursor.fetchall():
        writer.writerow(row)
    output.seek(0)
    return StreamingResponse(output, media_type="text/csv", headers={
        "Content-Disposition": "attachment; filename=leads.csv"
    })
