# app/services/emergency_service.py
import os, smtplib
from email.mime.text import MIMEText
from typing import Dict, Any

class EmergencyRules:
    EMERGENCY_KEYWORDS = [
        "chest pain", "seizure", "unconscious",
        "severe bleeding", "shortness of breath", "stroke"
    ]

    @classmethod
    def is_emergency(cls, text: str) -> bool:
        low = (text or "").lower()
        return any(k in low for k in cls.EMERGENCY_KEYWORDS)

class AlertDispatcher:
    """Sends email/SMS alerts via placeholders. Safe to no-op in classroom."""
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_pass = os.getenv("SMTP_PASS")
        self.alert_email_to = os.getenv("ALERT_EMAIL_TO")

        self.tw_sid = os.getenv("TWILIO_SID")
        self.tw_token = os.getenv("TWILIO_TOKEN")
        self.tw_from = os.getenv("TWILIO_FROM")
        self.alert_sms_to = os.getenv("ALERT_SMS_TO")

    def send_email(self, subject: str, body: str) -> Dict[str, Any]:
        if not (self.smtp_user and self.smtp_pass and self.alert_email_to):
            return {"ok": False, "reason": "SMTP not configured"}
        try:
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"] = self.smtp_user
            msg["To"] = self.alert_email_to
            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=15) as s:
                s.starttls()
                s.login(self.smtp_user, self.smtp_pass)
                s.send_message(msg)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "reason": str(e)}

    def send_sms(self, text: str) -> Dict[str, Any]:
        if not (self.tw_sid and self.tw_token and self.tw_from and self.alert_sms_to):
            return {"ok": False, "reason": "Twilio not configured"}
        try:
            import requests
            url = f"https://api.twilio.com/2010-04-01/Accounts/{self.tw_sid}/Messages.json"
            data = {"From": self.tw_from, "To": self.alert_sms_to, "Body": text}
            r = requests.post(url, data=data, auth=(self.tw_sid, self.tw_token), timeout=15)
            r.raise_for_status()
            return {"ok": True, "sid": r.json().get("sid")}
        except Exception as e:
            return {"ok": False, "reason": str(e)}
