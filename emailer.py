import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

def send_email(to_email, subject, html_content):
    """
    Sends an HTML email using SMTP settings from environment variables.
    """
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    email_user = os.getenv("EMAIL_USER")
    email_password = os.getenv("EMAIL_PASSWORD")
    
    if not email_user or not email_password:
        print("Error: EMAIL_USER or EMAIL_PASSWORD not set in environment.")
        return False
    
    msg = MIMEMultipart()
    msg['From'] = email_user
    msg['To'] = to_email
    msg['Subject'] = subject
    
    msg.attach(MIMEText(html_content, 'html'))
    
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(email_user, email_password)
        server.send_message(msg)
        server.quit()
        print(f"Email sent successfully to {to_email}")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

from matcher import get_text

def format_tender_html(suitable_tenders):
    """
    Formats the list of tenders into an HTML table.
    """
    if not suitable_tenders:
        return "<h3>No suitable tenders found for today.</h3>"
    
    rows = ""
    for tender, score, matches in suitable_tenders:
        notice_id = tender.get("publication-number", "unknown")
        # Construct the TED link.
        link = f"https://ted.europa.eu/en/notice/-/detail/{notice_id}"
        
        title = get_text(tender.get("notice-title"))
        matches_str = ", ".join(matches)
        
        rows += f"""
        <tr style="border-bottom: 1px solid #ddd;">
            <td style="padding: 10px;">
                <a href="{link}" target="_blank" style="font-weight: bold; color: #1a73e8;">{title}</a><br>
                <small style="color: #666;">ID: {notice_id}</small>
            </td>
            <td style="padding: 10px; color: #d93025; font-weight: bold;">{score}</td>
            <td style="padding: 10px;"><i>{matches_str}</i></td>
        </tr>
        """
        
    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color: #333;">
        <h2 style="color: #202124;">Daily Rad1x Tender Report</h2>
        <p>Found {len(suitable_tenders)} potential matches based on Rad1x solution criteria.</p>
        <table style="width: 100%; border-collapse: collapse; margin-top: 20px;">
            <thead style="background-color: #f8f9fa; border-bottom: 2px solid #ddd;">
                <tr>
                    <th style="padding: 10px; text-align: left;">Tender Title / Link</th>
                    <th style="padding: 10px; text-align: left;">Score</th>
                    <th style="padding: 10px; text-align: left;">Key Matches</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
        <p style="margin-top: 30px; font-size: 0.8em; color: #999;">
            This email was generated automatically by your TED-Rad1x Agent.
        </p>
    </body>
    </html>
    """
    return html
