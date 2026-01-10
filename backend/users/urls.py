from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, LoginView, LogoutView, 
    ProfileView, ChangePasswordView,
    ForgotPasswordView, VerifyOTPView, ResetPasswordView,
    UserListView, register_own_motorcycle, update_own_motorcycle, delete_own_motorcycle, OwnerListView, DriverListView, CustomerListView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset-password'),
    path('users/', UserListView.as_view(), name='user-list'),
    path('driver/motorcycle/', register_own_motorcycle, name='driver-register-motorcycle'),
    path('driver/motorcycle/update/', update_own_motorcycle, name='driver-update-motorcycle'),
    path('driver/motorcycle/delete/', delete_own_motorcycle, name='driver-delete-motorcycle'),
    path('owner/', OwnerListView.as_view(), name='owner-list'),
    path('driver/', DriverListView.as_view(), name='driver-list'),
    path('customer/', CustomerListView.as_view(), name='customer-list'),
]
