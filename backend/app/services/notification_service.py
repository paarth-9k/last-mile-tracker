import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import settings

logger = logging.getLogger(__name__)

class NotificationService:
    @staticmethod
    def send_email(to_email: str, subject: str, body: str):
        if not settings.SMTP_USER or settings.SMTP_USER == "your_brevo_email":
            logger.warning(f"Mock Email sent to {to_email}: {subject}")
            return

        try:
            msg = MIMEMultipart()
            msg['From'] = settings.SMTP_USER
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            logger.info(f"Real Email sent to {to_email}")
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")

    @staticmethod
    def send_sms(phone_number: str, message: str):
        """
        SMS Gateway Interface.
        Implemented as a logger for the assignment to avoid Twilio sandbox locks.
        In production, swap this for an AWS SNS or Twilio client implementation.
        """
        logger.info(f"[SMS DISPATCH] To {phone_number}: {message}")

    @classmethod
    def notify_status_change(cls, customer_email: str, order_id: int, new_status: str, notes: str = ""):
        subject = f"Update on your Order #{order_id}"
        body = f"Your order #{order_id} is now: {new_status}.\n"
        if notes:
            body += f"Notes: {notes}\n"
        
        cls.send_email(customer_email, subject, body)
        cls.send_sms("+91XXXXXXXXXX", f"Order #{order_id} status: {new_status}")