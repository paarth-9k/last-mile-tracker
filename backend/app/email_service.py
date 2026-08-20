import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_status_email(to_email: str, order_id: int, new_status: str, customer_name: str = "Customer"):
    subject = f"Logistics Update: Consignment #{order_id}"
    body = f"Hello {customer_name},\n\nYour consignment #{order_id} status has been updated to: {new_status}.\n\nTrack your order in the Customer Portal.\n\nThank you,\nLast-Mile Logistics Team"
    
    # Safely log to terminal for demo purposes
    print(f"\n{'='*40}")
    print(f"📧 EMAIL DISPATCHED TO: {to_email}")
    print(f"Subject: {subject}")
    print(f"Body:\n{body}")
    print(f"{'='*40}\n")

    # Real SMTP execution (if credentials exist in .env)
    sender_email = os.getenv("SMTP_EMAIL")
    sender_password = os.getenv("SMTP_PASSWORD")
    
    if sender_email and sender_password:
        try:
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
            server.quit()
        except Exception as e:
            print(f"Failed to send actual email: {e}")