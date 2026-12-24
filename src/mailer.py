"""Email alert for late arrivals, sent at most once per person and per day."""
import datetime
import os
import smtplib
from email.message import EmailMessage

import config

LOG_FILE = "sent_alerts.log"


def already_sent(name):
    today = datetime.date.today().isoformat()
    if not os.path.exists(LOG_FILE):
        return False
    with open(LOG_FILE, encoding="utf-8") as f:
        return f"{name},{today}" in f.read().splitlines()


def log_sent(name):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{name},{datetime.date.today().isoformat()}\n")


def send_late_alert(name):
    """Return True if the email was sent."""
    msg = EmailMessage()
    msg["Subject"] = "Alerte de retard"
    msg["From"] = config.SMTP_USERNAME
    msg["To"] = config.ALERT_RECIPIENT
    msg.set_content(
        f"{name} est arrivé(e) en retard.\n"
        f"Heure de pointage : {datetime.datetime.now():%H:%M:%S}\n\nCordialement"
    )
    try:
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()
            server.login(config.SMTP_USERNAME, config.SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except (OSError, smtplib.SMTPException) as e:
        print(f"Email not sent: {e}")
        return False
