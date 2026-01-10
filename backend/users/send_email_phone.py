import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from twilio.rest import Client

TWILIO_ACCOUNT_SID = 'AC51d49268bfb58915b33b9c9765ef4c43'
TWILIO_AUTH_TOKEN = 'ff33fec6d5dbc1933353ae5bdbbc064c'
TWILIO_PHONE_NUMBER = '+19787674127'
EMAIL_ADDRESS = 'biringaninedestin@gmail.com'
EMAIL_PASSWORD = ''

def send_email(recipient: str, subject: str, body: str) -> bool:
    """Envoie un email"""
    try:
        sender_email = EMAIL_ADDRESS
        sender_password = EMAIL_PASSWORD
        
        message = MIMEMultipart()
        message["From"] = sender_email
        message["To"] = recipient
        message["Subject"] = subject
        
        message.attach(MIMEText(body, "html"))
        
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(message)
        
        return True
    except Exception as e:
        print(f"Erreur lors de l'envoi de l'email: {e}")
        return False


def send_sms(phone_number: str, message: str) -> bool:
    """Envoie un SMS via Twilio"""
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        return True
    except Exception as e:
        print(f"Erreur lors de l'envoi du SMS: {e}")
        return False

# send_sms('+243970075385', 'Ceci est un message de test envoyé depuis Django. Destin vous souhaite une bonne journée! WEWA !')
# send_sms('+243970137369', 'Ceci est un message de test envoyé depuis Django. Destin vous souhaite une bonne journée! WEWA !')
send_sms('+243894097071', 'Ceci est un message de test envoyé depuis Django. Destin vous souhaite une bonne journée! WEWA !')