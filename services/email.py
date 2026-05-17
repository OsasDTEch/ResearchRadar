# services/email.py

import smtplib
import os
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("researchradar.email")


def send_report_email(to_email: str, subject: str, body: str):
    sender = os.getenv("GMAIL_SENDER")
    password = os.getenv("GMAIL_PASSWORD")

    if not sender or not password:
        logger.warning("Email skipped — GMAIL_SENDER or GMAIL_PASSWORD not set in .env")
        return

    try:
        msg = MIMEMultipart()
        msg["From"] = sender
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.sendmail(sender, to_email, msg.as_string())

        logger.info(f"Email sent to {to_email}")

    except Exception as e:
        logger.error(f"Email failed — {e}")
        # Don't crash the pipeline over email