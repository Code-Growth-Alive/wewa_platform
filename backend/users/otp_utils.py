"""
OTP Utility Functions for WEWA Platform
Handles OTP generation, validation, and delivery
"""
import random
import string
from datetime import timedelta
from django.utils import timezone
from django.core.cache import cache
from .send_email_phone import send_email, send_sms


def generate_otp(length=6):
    """Generate a random numeric OTP"""
    return ''.join(random.choices(string.digits, k=length))


def send_otp_via_email(email, otp, purpose='verification'):
    """Send OTP via email"""
    subject = "WEWA - Code de Vérification" if purpose == 'verification' else "WEWA - Réinitialisation du mot de passe"
    
    body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background: #f4f4f4; padding: 20px; border-radius: 10px;">
                <h2 style="color: #333;">WEWA Platform</h2>
                <p>Votre code de vérification est:</p>
                <h1 style="color: #4CAF50; font-size: 32px; letter-spacing: 5px;">{otp}</h1>
                <p>Ce code expire dans 10 minutes.</p>
                <p style="color: #666; font-size: 12px;">Si vous n'avez pas demandé ce code, veuillez ignorer cet email.</p>
            </div>
        </body>
    </html>
    """
    
    return send_email(email, subject, body)


def send_otp_via_sms(phone, otp, purpose='verification'):
    """Send OTP via SMS"""
    if purpose == 'verification':
        message = f"WEWA: Votre code de vérification est {otp}. Valide pour 10 minutes."
    else:
        message = f"WEWA: Code de réinitialisation: {otp}. Valide pour 10 minutes."
    
    return send_sms(phone, message)


def store_otp(user_id, otp, purpose='verification', timeout=600):
    """
    Store OTP in cache
    Args:
        user_id: User ID
        otp: The OTP code
        purpose: 'verification', 'login', or 'password_reset'
        timeout: Time in seconds (default 10 minutes)
    """
    cache_key = f'otp_{purpose}_{user_id}'
    cache.set(cache_key, otp, timeout=timeout)
    return cache_key


def verify_otp(user_id, otp, purpose='verification'):
    """
    Verify OTP from cache
    Returns: True if valid, False otherwise
    """
    cache_key = f'otp_{purpose}_{user_id}'
    cached_otp = cache.get(cache_key)
    
    if cached_otp and cached_otp == otp:
        # Delete OTP after successful verification
        cache.delete(cache_key)
        return True
    return False


def send_verification_otp(user):
    """
    Generate and send OTP for user verification
    Returns: (success, otp) tuple
    """
    otp = generate_otp()
    store_otp(user.id, otp, purpose='verification')
    
    # Try sending via email first, then SMS as fallback
    email_sent = send_otp_via_email(user.email, otp, purpose='verification')
    sms_sent = send_otp_via_sms(user.phone, otp, purpose='verification')
    
    return (email_sent or sms_sent, otp)


def send_login_otp(user):
    """
    Generate and send OTP for login verification
    Returns: (success, otp) tuple
    """
    otp = generate_otp()
    store_otp(user.id, otp, purpose='login')
    
    # Send via both email and SMS
    email_sent = send_otp_via_email(user.email, otp, purpose='verification')
    sms_sent = send_otp_via_sms(user.phone, otp, purpose='verification')
    
    return (email_sent or sms_sent, otp)


def send_password_reset_otp(user):
    """
    Generate and send OTP for password reset
    Returns: (success, otp) tuple
    """
    otp = generate_otp()
    store_otp(user.id, otp, purpose='password_reset')
    
    email_sent = send_otp_via_email(user.email, otp, purpose='password_reset')
    sms_sent = send_otp_via_sms(user.phone, otp, purpose='password_reset')
    
    return (email_sent or sms_sent, otp)
