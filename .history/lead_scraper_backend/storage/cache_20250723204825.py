# storage/cache.py
import sqlite3

conn = sqlite3.connect("db.sqlite3", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS leads (
    linkedin TEXT PRIMARY KEY,
    name TEXT,
    headline TEXT,
    email TEXT
)
""")
conn.commit()

def get_cached(linkedin_url):
    cursor.execute("SELECT name, headline, email FROM leads WHERE linkedin = ?", (linkedin_url,))
    row = cursor.fetchone()
    if row:
        return {"name": row[0], "headline": row[1], "email": row[2], "linkedin": linkedin_url}
    return None

def save_lead(data):
    cursor.execute("INSERT OR REPLACE INTO leads (linkedin, name, headline, email) VALUES (?, ?, ?, ?)",
                   (data["linkedin"], data["name"], data["headline"], data["email"]))
    conn.commit()
