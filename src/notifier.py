import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

GMAIL_ADDRESS      = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
NOTIFY_EMAIL       = os.getenv("NOTIFY_EMAIL")
TWILIO_SID         = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_TOKEN       = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_FROM        = os.getenv("TWILIO_WHATSAPP_FROM")
TWILIO_TO          = os.getenv("TWILIO_WHATSAPP_TO")

def format_lead_text(lead, index):
    lines = [
        f"LEAD {index}",
        f"Type     : {lead.get('lead_type', 'unknown').upper()}",
        f"Company  : {lead.get('company') or 'Not mentioned'}",
        f"Name     : {lead.get('name') or 'Not mentioned'}",
        f"Location : {lead.get('location') or 'Not mentioned'}",
        f"Needs    : {lead.get('product_needed') or 'Not specified'}",
        f"Quantity : {lead.get('quantity') or 'Not specified'}",
        f"Email    : {lead.get('contact_email') or 'Not found'}",
        f"Phone    : {lead.get('contact_phone') or 'Not found'}",
        f"Connect  : {lead.get('how_to_connect') or 'Visit source URL'}",
        f"Source   : {lead.get('source_url')}",
        f"Why      : {lead.get('reasoning')}",
    ]
    return '\n'.join(lines)

def send_email(leads):
    if not leads:
        return

    try:
        now = datetime.now().strftime('%d %b %Y, %I:%M %p')
        subject = f"Lead Digest — {len(leads)} new leads — {now}"

        body_parts = [
            f"Atlas AgroFood Lead Intelligence",
            f"Found {len(leads)} new leads\n",
            "=" * 50
        ]

        for i, lead in enumerate(leads, 1):
            body_parts.append(format_lead_text(lead, i))
            body_parts.append("=" * 50)

        body = '\n\n'.join(body_parts)

        msg = MIMEMultipart()
        msg['From']    = GMAIL_ADDRESS
        msg['To']      = NOTIFY_EMAIL
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
            server.send_message(msg)

        print(f"Email sent — {len(leads)} leads.")

    except Exception as e:
        print(f"Email error: {e}")

def send_whatsapp(leads):
    if not leads:
        return

    try:
        twilio_client = Client(TWILIO_SID, TWILIO_TOKEN)
        now = datetime.now().strftime('%d %b %Y, %I:%M %p')

        # WhatsApp has a 1600 char limit per message
        # so we send one message per lead
        header = f"Atlas AgroFood — {len(leads)} new lead(s) — {now}"
        twilio_client.messages.create(
            body=header,
            from_=TWILIO_FROM,
            to=TWILIO_TO
        )

        for i, lead in enumerate(leads, 1):
            text = format_lead_text(lead, i)
            twilio_client.messages.create(
                body=text,
                from_=TWILIO_FROM,
                to=TWILIO_TO
            )

        print(f"WhatsApp sent — {len(leads)} messages.")

    except Exception as e:
        print(f"WhatsApp error: {e}")

def send(leads):
    if not leads:
        print("No new leads to send.")
        return

    print(f"Sending {len(leads)} leads via email and WhatsApp...")
    send_email(leads)
    send_whatsapp(leads)