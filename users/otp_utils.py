"""
OTP Utility Functions for WEWA Platform
Handles OTP generation, storage, and verification
"""
import random
import string
from django.core.cache import cache
from .send_email_phone import send_sms


def generate_otp(length=6):
    """Generate a random numeric OTP"""
    return ''.join(random.choices(string.digits, k=length))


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
    Generate OTP for user verification
    Returns: (success, otp) tuple
    """
    otp = generate_otp()
    store_otp(user.id, otp, purpose='verification')
    return (_send_otp_sms(user, otp, 'vérification'), otp)


def send_login_otp(user):
    """
    Generate OTP for login verification
    Returns: (success, otp) tuple
    """
    otp = generate_otp()
    store_otp(user.id, otp, purpose='login')
    return (_send_otp_sms(user, otp, 'connexion'), otp)


def send_password_reset_otp(user):
    """
    Generate OTP for password reset
    Returns: (success, otp) tuple
    """
    otp = generate_otp()
    store_otp(user.id, otp, purpose='password_reset')
    return (_send_otp_sms(user, otp, 'réinitialisation du mot de passe'), otp)


def _send_otp_sms(user, otp, purpose_label):
    """Send an OTP to the user's phone number if one is available."""
    if not user.phone:
        return False

    message = f"Votre code WEWA de {purpose_label} est {otp}. Il expire dans 10 minutes."
    return send_sms(user.phone, message)
