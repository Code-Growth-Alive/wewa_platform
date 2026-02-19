"""
Email and SMS utility functions for WEWA Platform
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from decouple import config

# Email configuration
EMAIL_ADDRESS = config('EMAIL_ADDRESS', default='biringaninedestin@gmail.com')
EMAIL_PASSWORD = config('EMAIL_PASSWORD', default='')

# Twilio configuration
TWILIO_ACCOUNT_SID = config('TWILIO_ACCOUNT_SID', default='AC51d49268bfb58915b33b9c9765ef4c43')
TWILIO_AUTH_TOKEN = config('TWILIO_AUTH_TOKEN', default='ff33fec6d5dbc1933353ae5bdbbc064c')
TWILIO_PHONE_NUMBER = config('TWILIO_PHONE_NUMBER', default='+19787674127')


def send_email(recipient: str, subject: str, body: str) -> bool:
    """
    Send email to recipient
    
    Args:
        recipient: Email address
        subject: Email subject
        body: HTML email body
        
    Returns:
        bool: True if sent successfully, False otherwise
    """
    try:
        sender_email = EMAIL_ADDRESS
        sender_password = EMAIL_PASSWORD
        
        if not sender_password:
            print("Warning: EMAIL_PASSWORD not configured. Email not sent.")
            return False
        
        message = MIMEMultipart()
        message["From"] = sender_email
        message["To"] = recipient
        message["Subject"] = subject
        
        message.attach(MIMEText(body, "html"))
        
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(message)
        
        print(f"Email sent successfully to {recipient}")
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def send_sms(phone_number: str, message: str) -> bool:
    """
    Send SMS via Twilio
    
    Args:
        phone_number: Phone number with country code (e.g., +243123456789)
        message: SMS message text
        
    Returns:
        bool: True if sent successfully, False otherwise
    """
    try:
        # Try importing Twilio
        try:
            from twilio.rest import Client
        except ImportError:
            print("Warning: Twilio library not installed. SMS not sent.")
            print(f"SMS to {phone_number}: {message}")
            return False
        
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        
        print(f"SMS sent successfully to {phone_number}")
        return True
    except Exception as e:
        print(f"Error sending SMS: {e}")
        print(f"SMS to {phone_number}: {message}")
        return False
