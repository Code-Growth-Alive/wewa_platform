"""
Mobile API URLs for WEWA Platform
All mobile endpoints under /api/mobile/
"""
from django.urls import path
from .mobile_views import (
    MobileRegisterView,
    MobileLoginView,
    MobileVerifyOTPView,
    MobileForgotPasswordView,
    MobileResetPasswordView,
    MobileLogoutView
)

urlpatterns = [
    # Mobile Authentication Endpoints
    path('auth/register', MobileRegisterView.as_view(), name='mobile-register'),
    path('auth/login', MobileLoginView.as_view(), name='mobile-login'),
    path('auth/verify-otp', MobileVerifyOTPView.as_view(), name='mobile-verify-otp'),
    path('auth/forgot-password', MobileForgotPasswordView.as_view(), name='mobile-forgot-password'),
    path('auth/reset-password', MobileResetPasswordView.as_view(), name='mobile-reset-password'),
    path('auth/logout', MobileLogoutView.as_view(), name='mobile-logout'),
]
