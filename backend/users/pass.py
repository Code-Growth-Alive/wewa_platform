from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, LoginView, LogoutView, 
    ProfileView, ChangePasswordView,
    ForgotPasswordView, VerifyOTPView, ResetPasswordView,
    UserListView,
    register_own_motorcycle, update_own_motorcycle, delete_own_motorcycle,
    update_location, toggle_availability
)

urlpatterns = [
    # Authentication
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Profile Management
    path('profile/', ProfileView.as_view(), name='profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),
    
    # Password Reset
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset-password'),
    
    # User Management (Admin)
    path('users/', UserListView.as_view(), name='user-list'),
    
    # Driver Self-Management
    path('driver/motorcycle/', register_own_motorcycle, name='driver-register-motorcycle'),
    path('driver/motorcycle/update/', update_own_motorcycle, name='driver-update-motorcycle'),
    path('driver/motorcycle/delete/', delete_own_motorcycle, name='driver-delete-motorcycle'),
    
    # Driver Location & Availability
    path('driver/location/', update_location, name='driver-update-location'),
    path('driver/availability/', toggle_availability, name='driver-toggle-availability'),
]


# Ajoutez aussi dans le fichier principal urls.py du projet

# wewa/urls.py

