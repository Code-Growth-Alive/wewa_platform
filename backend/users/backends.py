"""
Custom authentication backends for WEWA Platform
"""
from django.contrib.auth.backends import ModelBackend
from .models import User


class EmailAuthBackend(ModelBackend):
    """
    Custom authentication backend for admin panel using email
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authenticate using email for admin/staff users
        """
        if username is None:
            username = kwargs.get('email')
        
        if username is None or password is None:
            return None
        
        try:
            # Try to authenticate with email
            user = User.objects.get(email=username)
            
            # Check password
            if user.check_password(password):
                return user
        except User.DoesNotExist:
            return None
        
        return None
    
    def get_user(self, user_id):
        """
        Get user by ID
        """
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None


class PhoneAuthBackend(ModelBackend):
    """
    Custom authentication backend using phone
    Fallback for backward compatibility
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authenticate using phone number
        """
        if username is None:
            username = kwargs.get('phone')
        
        if username is None or password is None:
            return None
        
        try:
            # Try to authenticate with phone
            user = User.objects.get(phone=username)
            
            # Check password
            if user.check_password(password):
                return user
        except User.DoesNotExist:
            return None
        
        return None
    
    def get_user(self, user_id):
        """
        Get user by ID
        """
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
