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
from .passenger_mobile_views import (
    PassengerProfileView,
    PassengerUploadPhotoView,
    PassengerActivitiesView,
    PassengerStatisticsView,
    PassengerEmergencyAlertView,
    PassengerReportProblemView
)

urlpatterns = [
    # Mobile Authentication Endpoints
    path('auth/register', MobileRegisterView.as_view(), name='mobile-register'),
    path('auth/login', MobileLoginView.as_view(), name='mobile-login'),
    path('auth/verify-otp', MobileVerifyOTPView.as_view(), name='mobile-verify-otp'),
    path('auth/forgot-password', MobileForgotPasswordView.as_view(), name='mobile-forgot-password'),
    path('auth/reset-password', MobileResetPasswordView.as_view(), name='mobile-reset-password'),
    path('auth/logout', MobileLogoutView.as_view(), name='mobile-logout'),
    
    # Mobile Passenger (Customer) Endpoints
    path('passengers/me', PassengerProfileView.as_view(), name='mobile-passenger-profile'),
    path('passengers/upload-photo', PassengerUploadPhotoView.as_view(), name='mobile-passenger-upload-photo'),
    path('passengers/activities', PassengerActivitiesView.as_view(), name='mobile-passenger-activities'),
    path('passengers/statistics', PassengerStatisticsView.as_view(), name='mobile-passenger-statistics'),
    path('passengers/emergency-alert', PassengerEmergencyAlertView.as_view(), name='mobile-passenger-emergency-alert'),
    path('passengers/report-problem', PassengerReportProblemView.as_view(), name='mobile-passenger-report-problem'),
]
