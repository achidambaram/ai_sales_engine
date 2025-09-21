# scraper/email_predictor.py
def predict_email(name, domain):
    parts = name.lower().split()
    if len(parts) >= 2:
        return f"{parts[0]}.{parts[-1]}@{domain}"
    return None
