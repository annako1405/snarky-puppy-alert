import os
import smtplib
from email.mime.text import MIMEText
import requests
from bs4 import BeautifulSoup

# הגדרות
URLS_TO_CHECK = [
    "https://www.cheltenhamfestivals.org/festivals/jazz-festival",
    "https://www.snarkypuppy.com/tour"
]
GMAIL_USER = os.environ["GMAIL_USER"]
GMAIL_APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]
RECIPIENT_EMAIL = os.environ["RECIPIENT_EMAIL"]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def send_email(found_details):
    subject = "נפתחה הרשמה! כרטיסים ל-Snarky Puppy בצ'לטנהאם 🎷"
    body = f"""היי!
    
הבוט זיהה עדכון לגבי מכירת הכרטיסים להופעה של Snarky Puppy בצ'לטנהאם ג'אז פסטיבל (30 באפריל 2027)!

פרטים שנמצאו:
{found_details}

קישורים מהירים להזמנה:
- אתר הפסטיבל: https://www.cheltenhamfestivals.org/festivals/jazz-festival
- אתר הלהקה: https://www.snarkypuppy.com/tour
"""
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = GMAIL_USER
    msg["To"] = RECIPIENT_EMAIL

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_USER, RECIPIENT_EMAIL, msg.as_string())
    print("Email sent successfully!")

def check_sites():
    alerts = []

    # 1. בדיקת אתר הטור של Snarky Puppy
    try:
        resp = requests.get("https://www.snarkypuppy.com/tour", headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text(" ", strip=True)
        
        # חיפוש האזור של Cheltenham ובדיקה אם סטטוס הכרטיסים השתנה מ-Coming Soon / Info
        if "Cheltenham" in text:
            idx = text.find("Cheltenham")
            snippet = text[max(0, idx - 100):min(len(text), idx + 250)]
            keywords = ["Tickets", "Buy", "On Sale", "Book", "Available"]
            if any(k.lower() in snippet.lower() for k in keywords) and "coming soon" not in snippet.lower():
                alerts.append(f"עדכון באתר Snarky Puppy:\n{snippet}")
    except Exception as e:
        print(f"Error checking Snarky Puppy site: {e}")

    # 2. בדיקת אתר Cheltenham Jazz Festival
    try:
        resp = requests.get("https://www.cheltenhamfestivals.org/festivals/jazz-festival", headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text(" ", strip=True)
        
        if "snarky puppy" in text.lower() or "on sale" in text.lower() or "2027" in text.lower():
            if "snarky puppy" in text.lower():
                alerts.append("השם 'Snarky Puppy' הופיע באתר של Cheltenham Jazz Festival!")
            elif "tickets on sale" in text.lower() or "book now" in text.lower():
                alerts.append("נפתחה מכירת כרטיסים כללית באתר Cheltenham Jazz Festival!")
    except Exception as e:
        print(f"Error checking Cheltenham site: {e}")

    if alerts:
        send_email("\n\n".join(alerts))
    else:
        print("No ticket updates yet.")

if __name__ == "__main__":
    check_sites()
