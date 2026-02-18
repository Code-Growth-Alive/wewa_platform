# users/urls.py - COMPLETE avec ViewSet

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, LoginView, LogoutView, 
    ProfileView, ChangePasswordView,
    ForgotPasswordView, VerifyOTPView, ResetPasswordView,
    RequestOTPView, VerifyOTPLoginView,
    UserViewSet,
    register_own_motorcycle, update_own_motorcycle, delete_own_motorcycle,
    update_location, toggle_availability, owner_profile,
    my_notifications, my_sos_alerts, my_messages, send_user_message, trigger_user_sos
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    # Authentication
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # OTP Authentication (Passwordless Login)
    path('auth/request-otp/', RequestOTPView.as_view(), name='request-otp'),
    path('auth/verify-otp/', VerifyOTPLoginView.as_view(), name='verify-otp-login'),
    
    # Profile Management
    path('profile/', ProfileView.as_view(), name='profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),
    
    # User Notifications, Messages & SOS (Integrated in Profile)
    path('profile/notifications/', my_notifications, name='my-notifications'),
    path('profile/sos-alerts/', my_sos_alerts, name='my-sos-alerts'),
    path('profile/messages/', my_messages, name='my-messages'),
    path('profile/send-message/', send_user_message, name='send-message'),
    path('profile/trigger-sos/', trigger_user_sos, name='trigger-sos'),
    
    # Password Reset
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset-password'),
    
    # User Management avec Stats (Router)
    path('', include(router.urls)),
    
    # Driver Self-Management
    path('driver/motorcycle/', register_own_motorcycle, name='driver-register-motorcycle'),
    path('driver/motorcycle/update/', update_own_motorcycle, name='driver-update-motorcycle'),
    path('driver/motorcycle/delete/', delete_own_motorcycle, name='driver-delete-motorcycle'),
    
    # Driver Location & Availability
    path('driver/location/', update_location, name='driver-update-location'),
    path('driver/availability/', toggle_availability, name='driver-toggle-availability'),
    
    # Owner Profile
    path('owner/profile/', owner_profile, name='owner-profile'),
]