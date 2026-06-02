from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

# Import ViewSets
from users.views import UserViewSet
from rides.views import RideViewSet, DeliveryViewSet
from motorcycles.views import MotorcycleViewSet, FleetManagementViewSet, MaintenanceViewSet
from payments.views import PaymentViewSet, RevenueViewSet, PricingViewSet, PricingConfigViewSet
from notifications.views import NotificationViewSet, MessageViewSet, SOSViewSet, RatingViewSet
from core.history_views import (
    UserHistoryViewSet,
    RideHistoryViewSet,
    MotorcycleHistoryViewSet,
    PaymentHistoryViewSet
)

# Import Views
from users.views import (
    RegisterView, LoginView, LogoutView, 
    ProfileView, ChangePasswordView, AdminVerificationView,
    ForgotPasswordView, VerifyOTPView, ResetPasswordView,
    register_own_motorcycle, update_own_motorcycle, delete_own_motorcycle,
    update_location, toggle_availability, owner_profile,
    my_notifications, my_sos_alerts, my_messages, send_user_message, trigger_user_sos
)
from users.admin_views import (
    AdminLoginView, AdminLogoutView,
    AdminForgotPasswordView, AdminChangePasswordView,
    AdminAccountVerifyView
)
from users.affiliation_views import (
    AffiliationAssignMotoView,
    AffiliationDeleteView,
    AffiliationRespondView,
    DriverProfilePatchView,
    OwnerAffiliationListView,
    OwnerSearchView
)
from core.views import dashboard_view, analytics_view, health_check
from rides.mobile_views import MobileCourseDeleteView, MobileCancelPendingByClientView
from payments.mobile_payment_views import MobileCashPaymentConfirmView, MobilePaymentCreateView
from payments.mobile_finance_views import MobileRoleRevenueSummaryView
from users.nearby_views import NearbyDriversView
from notifications.cotation_views import CotationCreateView
from core.archive_views import ArchiveDownloadView, ArchiveGenerateView
from rides.mobile_delivery_views import (
    MobileDeliveryAcceptView,
    MobileDeliveryConfirmDepositView,
    MobileDeliveryConfirmPickupView,
    MobileDeliveryCreateView,
    MobileDeliveryDetailView,
    MobileDeliverySignalDepositView,
    MobileDeliveryTrackingView
)

# Create router for ViewSets
router = DefaultRouter()

# Users
router.register(r'users', UserViewSet, basename='user')

# Rides & Deliveries
router.register(r'rides', RideViewSet, basename='ride')
router.register(r'deliveries', DeliveryViewSet, basename='delivery')

# Motorcycles & Fleet
router.register(r'motorcycles', MotorcycleViewSet, basename='motorcycle')
router.register(r'fleet', FleetManagementViewSet, basename='fleet')
router.register(r'maintenance', MaintenanceViewSet, basename='maintenance')

# Payments & Revenue
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'revenues', RevenueViewSet, basename='revenue')
router.register(r'pricing', PricingViewSet, basename='pricing')
router.register(r'pricing-configs', PricingConfigViewSet, basename='pricing-config')

# Notifications & Communication
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'messages', MessageViewSet, basename='message')
router.register(r'sos', SOSViewSet, basename='sos')
router.register(r'ratings', RatingViewSet, basename='rating')

# History (Audit Trail)
router.register(r'history/users', UserHistoryViewSet, basename='user-history')
router.register(r'history/rides', RideHistoryViewSet, basename='ride-history')
router.register(r'history/motorcycles', MotorcycleHistoryViewSet, basename='motorcycle-history')
router.register(r'history/payments', PaymentHistoryViewSet, basename='payment-history')

urlpatterns = [
    # Authentication (Admin/Owner)
    path('auth/register/', RegisterView.as_view(), name='web-register'),
    path('auth/login/', AdminLoginView.as_view(), name='web-login'),
    path('auth/logout/', AdminLogoutView.as_view(), name='web-logout'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='web-token-refresh'),
    path('auth/change-password/', AdminChangePasswordView.as_view(), name='web-change-password'),
    path('auth/forgot-password/', AdminForgotPasswordView.as_view(), name='web-forgot-password'),
    path('auth/verify-otp/', VerifyOTPView.as_view(), name='web-verify-otp'),
    path('auth/reset-password/', ResetPasswordView.as_view(), name='web-reset-password'),
    
    # Admin Management
    path('admin/verify/', AdminVerificationView.as_view(), name='web-admin-verify'),
    path('admin/verify-account/', AdminAccountVerifyView.as_view(), name='web-admin-account-verify'),
    
    # Profile Management
    path('profile/', ProfileView.as_view(), name='web-profile'),
    path('profile/notifications/', my_notifications, name='web-my-notifications'),
    path('profile/sos-alerts/', my_sos_alerts, name='web-my-sos-alerts'),
    path('profile/messages/', my_messages, name='web-my-messages'),
    path('profile/send-message/', send_user_message, name='web-send-message'),
    path('profile/trigger-sos/', trigger_user_sos, name='web-trigger-sos'),
    
    # Driver Self-Management
    path('driver/motorcycle/', register_own_motorcycle, name='web-driver-register-motorcycle'),
    path('driver/motorcycle/update/', update_own_motorcycle, name='web-driver-update-motorcycle'),
    path('driver/motorcycle/delete/', delete_own_motorcycle, name='web-driver-delete-motorcycle'),
    path('driver/location/update/', update_location, name='web-driver-update-location'),
    path('driver/availability/toggle/', toggle_availability, name='web-driver-toggle-availability'),
    path('drivers/<int:driver_id>/profile', DriverProfilePatchView.as_view(), name='web-driver-profile-patch'),
    
    # Owner Management
    # NOTE: owners/search and affiliations creation are mobile-only (see mobile_urls.py)
    path('owner/affiliations/<int:affiliation_id>', AffiliationDeleteView.as_view(), name='web-affiliation-delete'),
    path('owner/affiliations/<int:affiliation_id>/respond', AffiliationRespondView.as_view(), name='web-affiliation-respond'),
    path('owner/affiliations/<int:affiliation_id>/assign-moto', AffiliationAssignMotoView.as_view(), name='web-affiliation-assign-moto'),
    path('owner/profile/', owner_profile, name='web-owner-profile'),
    path('owner/affiliations/', OwnerAffiliationListView.as_view(), name='web-owner-affiliations'),
    
    # Dashboard & Analytics
    path('payments/create', MobilePaymentCreateView.as_view(), name='web-payment-create'),
    path('payments/<int:payment_id>/confirm-cash', MobileCashPaymentConfirmView.as_view(), name='web-payment-confirm-cash'),
    path('finance/revenues', MobileRoleRevenueSummaryView.as_view(), name='web-role-revenue-summary'),
    path('drivers/nearby', NearbyDriversView.as_view(), name='web-nearby-drivers'),
    path('cotations', CotationCreateView.as_view(), name='web-cotation-create'),
    path('archives/generate', ArchiveGenerateView.as_view(), name='web-archives-generate'),
    path('archives/<str:dataset>.<str:file_format>', ArchiveDownloadView.as_view(), name='web-archives-download'),
    path('courses/<int:course_id>', MobileCourseDeleteView.as_view(), name='web-course-delete'),
    path('rides/cancel-pending-by-client', MobileCancelPendingByClientView.as_view(), name='web-rides-cancel-pending-by-client'),
    path('deliveries/create', MobileDeliveryCreateView.as_view(), name='web-delivery-create'),
    path('deliveries/<int:delivery_id>', MobileDeliveryDetailView.as_view(), name='web-delivery-detail'),
    path('deliveries/<int:delivery_id>/accept', MobileDeliveryAcceptView.as_view(), name='web-delivery-accept'),
    path('deliveries/<int:delivery_id>/confirm-pickup', MobileDeliveryConfirmPickupView.as_view(), name='web-delivery-confirm-pickup'),
    path('deliveries/<int:delivery_id>/signal-deposit', MobileDeliverySignalDepositView.as_view(), name='web-delivery-signal-deposit'),
    path('deliveries/<int:delivery_id>/confirm-deposit', MobileDeliveryConfirmDepositView.as_view(), name='web-delivery-confirm-deposit'),
    path('deliveries/<int:delivery_id>/tracking', MobileDeliveryTrackingView.as_view(), name='web-delivery-tracking'),
    path('dashboard/', dashboard_view, name='web-dashboard'),
    path('analytics/', analytics_view, name='web-analytics'),
    path('health/', health_check, name='web-health-check'),
    
    # All ViewSet Routes (REST API)
    path('', include(router.urls)),
]
