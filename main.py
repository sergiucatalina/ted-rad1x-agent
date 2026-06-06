from scraper import get_tenders
from matcher import is_suitable
from emailer import format_tender_html, send_email
import os
from dotenv import load_dotenv

load_dotenv()

TARGET_EMAIL = "sergiu.catalina@realworld-systems.com"

def main():
    # 1. Fetch tenders from the last day
    tenders = get_tenders(days_back=1)
    
    # 2. Filter and score
    suitable_tenders = []
    for tender in tenders:
        suitable, score, matches = is_suitable(tender)
        if suitable:
            suitable_tenders.append((tender, score, matches))
    
    # Sort by score descending
    suitable_tenders.sort(key=lambda x: x[1], reverse=True)
    
    # 3. Format and send email
    content = format_tender_html(suitable_tenders)
    
    subject = f"TED Tenders Report: {len(suitable_tenders)} potential matches for Rad1x"
    
    print(f"Final count of suitable tenders: {len(suitable_tenders)}")
    
    if suitable_tenders:
        send_email(TARGET_EMAIL, subject, content)
    else:
        print("No suitable tenders found today. Skipping email.")

if __name__ == "__main__":
    main()
