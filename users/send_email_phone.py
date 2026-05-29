"""
Email and SMS utility functions for WEWA Platform
"""
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from django.conf import settings
from decouple import config

logger = logging.getLogger(__name__)

# Email configuration
EMAIL_ADDRESS = config('EMAIL_ADDRESS', default='biringaninedestin@gmail.com')
EMAIL_PASSWORD = config('EMAIL_PASSWORD', default='')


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
    Send SMS
    
    Args:
        phone_number: Phone number with country code (e.g., +243123456789)
        message: SMS message text
        
    Returns:
        bool: True if sent successfully, False otherwise
    """
    logger.warning("SMS sending is disabled. SMS not sent to %s.", phone_number)
    if settings.DEBUG:
        logger.info("DEBUG SMS to %s: %s", phone_number, message)
    return False

    # account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', '')
    # auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', '')
    # from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', '')
    #
    # if not all([account_sid, auth_token, from_number]):
    #     logger.warning("SMS provider is not fully configured. SMS not sent to %s.", phone_number)
    #     if settings.DEBUG:
    #         logger.info("DEBUG SMS to %s: %s", phone_number, message)
    #     return False
    #
    # try:
    #     from twilio.rest import Client
    # except ImportError:
    #     logger.error("SMS library is not installed. SMS not sent to %s.", phone_number)
    #     if settings.DEBUG:
    #         logger.info("DEBUG SMS to %s: %s", phone_number, message)
    #     return False
    #
    # try:
    #     client = Client(account_sid, auth_token)
    #     sms = client.messages.create(
    #         body=message,
    #         from_=from_number,
    #         to=phone_number
    #     )
    #
    #     logger.info("SMS sent to %s: %s", phone_number, sms.sid)
    #     return True
    # except Exception as e:
    #     logger.error("Error sending SMS to %s: %s", phone_number, e)
    #     if settings.DEBUG:
    #         logger.info("DEBUG SMS to %s: %s", phone_number, message)
    #     return False
