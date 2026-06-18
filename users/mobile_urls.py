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
from rides.mobile_views import (
    MobileCourseDeleteView,
    MobileRideCreateView,
    MobileRideDetailView,
    MobileRideCancelView,
    MobileRideStartView,
    MobileRideCompleteView,
    MobileRideHistoryView,
    MobileRideActiveView
)
from rides.mobile_delivery_views import (
    MobileDeliveryAcceptView,
    MobileDeliveryConfirmDepositView,
    MobileDeliveryConfirmPickupView,
    MobileDeliveryCreateView,
    MobileDeliveryDetailView,
    MobileDeliverySignalDepositView,
    MobileDeliveryTrackingView
)
from rides.mobile_notification_views import (
    MobileDriverArrivedView,
    MobilePaymentConfirmView
)
from notifications.cotation_views import CotationCreateView
from notifications.mobile_views import (
    MobileNotificationListView,
    MobileUnreadCountView,
    MobileNotificationMarkReadView,
    MobileNotificationMarkAllReadView
)
from .tracking_views import (
    MobileLocationUpdateView,
    MobileDriverLocationView,
    MobileRideLocationView
)
from .nearby_views import NearbyDriversView
from payments.mobile_finance_views import (
    MobileDriverDailyEarningsView,
    MobileDriverWeeklyEarningsView,
    MobileDriverMonthlyEarningsView,
    MobilePlatformTotalRevenueView,
    MobilePlatformDailyRevenueView,
    MobileRoleRevenueSummaryView
)
from payments.mobile_pricing_views import (
    MobilePriceEstimateView
)
from payments.mobile_payment_views import (
    MobileCashPaymentConfirmView,
    MobilePaymentCreateView,
    MobilePayWithFlexPayView,
    MobilePaymentListView,
    MobilePaymentDetailView,
    MobilePaymentMethodsView,
    MobilePaymentMethodPatchView,
    MobileRidePaymentDetailView
)
from .driver_mobile_views import (
    MobileDriverMeView,
    MobileDriverMeUpdateView,
    MobileDriverUploadDocumentsView,
    MobileDriverToggleAvailabilityView,
    MobileDriverRequestsView,
    MobileDriverAcceptRideView,
    MobileDriverRejectRideView,
    MobileDriverConfirmCodeView,
    MobileDriverActivitiesView,
    MobileDriverRevenuesView,
    MobileDriverUpdatePicture
)
from .admin_mobile_views import (
    MobileAdminDriversView,
    MobileAdminDriverValidateView,
    MobileAdminDriverSuspendView,
    MobileAdminRidesView,
    MobileAdminStatisticsView,
    MobileAdminSettingsPricingView,
    MobileAdminSettingsCommissionView
)
from .affiliation_views import (
    AffiliationAssignMotoView,
    AffiliationCreateView,
    AffiliationDeleteView,
    AffiliationRespondView,
    DriverProfilePatchView,
    OwnerSearchView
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
    
    # Mobile Driver Endpoints
    path('drivers/me', MobileDriverMeView.as_view(), name='mobile-driver-me'),
    path('drivers/me/update', MobileDriverMeUpdateView.as_view(), name='mobile-driver-me-update'),
    path('drivers/update-picture', MobileDriverUpdatePicture.as_view(), name='mobile-driver-update-picture'),
    path('drivers/upload-documents', MobileDriverUploadDocumentsView.as_view(), name='mobile-driver-upload-documents'),
    path('drivers/toggle-availability', MobileDriverToggleAvailabilityView.as_view(), name='mobile-driver-toggle-availability'),
    path('drivers/requests', MobileDriverRequestsView.as_view(), name='mobile-driver-requests'),
    path('drivers/accept-ride', MobileDriverAcceptRideView.as_view(), name='mobile-driver-accept-ride'),
    path('drivers/reject-ride', MobileDriverRejectRideView.as_view(), name='mobile-driver-reject-ride'),
    path('drivers/confirm-code', MobileDriverConfirmCodeView.as_view(), name='mobile-driver-confirm-code'),
    path('drivers/activities', MobileDriverActivitiesView.as_view(), name='mobile-driver-activities'),
    path('drivers/revenues', MobileDriverRevenuesView.as_view(), name='mobile-driver-revenues'),
    path('drivers/<int:driver_id>/profile', DriverProfilePatchView.as_view(), name='mobile-driver-profile-patch'),
    path('owners/search', OwnerSearchView.as_view(), name='mobile-owner-search'),
    path('drivers/affiliations', AffiliationCreateView.as_view(), name='mobile-affiliation-create'),
    
    # Mobile Rides Endpoints
    path('rides/create', MobileRideCreateView.as_view(), name='mobile-ride-create'),
    path('rides/<int:ride_id>', MobileRideDetailView.as_view(), name='mobile-ride-detail'),
    path('rides/cancel', MobileRideCancelView.as_view(), name='mobile-ride-cancel'),
    path('rides/start', MobileRideStartView.as_view(), name='mobile-ride-start'),
    path('rides/complete', MobileRideCompleteView.as_view(), name='mobile-ride-complete'),
    path('rides/history', MobileRideHistoryView.as_view(), name='mobile-ride-history'),
    path('rides/active', MobileRideActiveView.as_view(), name='mobile-ride-active'),
    path('rides/driver-arrived', MobileDriverArrivedView.as_view(), name='mobile-driver-arrived'),
    path('courses/<int:course_id>', MobileCourseDeleteView.as_view(), name='mobile-course-delete'),
    path('deliveries/create', MobileDeliveryCreateView.as_view(), name='mobile-delivery-create'),
    path('deliveries/<int:delivery_id>', MobileDeliveryDetailView.as_view(), name='mobile-delivery-detail'),
    path('deliveries/<int:delivery_id>/accept', MobileDeliveryAcceptView.as_view(), name='mobile-delivery-accept'),
    path('deliveries/<int:delivery_id>/confirm-pickup', MobileDeliveryConfirmPickupView.as_view(), name='mobile-delivery-confirm-pickup'),
    path('deliveries/<int:delivery_id>/signal-deposit', MobileDeliverySignalDepositView.as_view(), name='mobile-delivery-signal-deposit'),
    path('deliveries/<int:delivery_id>/confirm-deposit', MobileDeliveryConfirmDepositView.as_view(), name='mobile-delivery-confirm-deposit'),
    path('deliveries/<int:delivery_id>/tracking', MobileDeliveryTrackingView.as_view(), name='mobile-delivery-tracking'),
    
    # Mobile Pricing Endpoints
    path('pricing/estimate', MobilePriceEstimateView.as_view(), name='mobile-price-estimate'),
    
    # Mobile Payment Endpoints
    path('payments', MobilePaymentListView.as_view(), name='mobile-payment-list'),
    path('payments/create', MobilePaymentCreateView.as_view(), name='mobile-payment-create'),
    path('payments/pay', MobilePayWithFlexPayView.as_view(), name='mobile-payment-pay'),
    path('payments/confirm', MobilePaymentConfirmView.as_view(), name='mobile-payment-confirm'),
    path('payments/ride/<int:ride_id>', MobileRidePaymentDetailView.as_view(), name='mobile-ride-payment-detail'),
    path('payments/<int:payment_id>', MobilePaymentDetailView.as_view(), name='mobile-payment-detail'),
    path('payments/methods', MobilePaymentMethodsView.as_view(), name='mobile-payment-methods'),
    path('payments/<int:payment_id>/method', MobilePaymentMethodPatchView.as_view(), name='mobile-payment-method-patch'),
    path('payments/<int:payment_id>/confirm-cash', MobileCashPaymentConfirmView.as_view(), name='mobile-payment-confirm-cash'),
    path('cotations', CotationCreateView.as_view(), name='mobile-cotation-create'),

    # Mobile Notification Endpoints
    path('notifications', MobileNotificationListView.as_view(), name='mobile-notification-list'),
    path('notifications/unread-count', MobileUnreadCountView.as_view(), name='mobile-notification-unread-count'),
    path('notifications/<int:notification_id>/mark-read', MobileNotificationMarkReadView.as_view(), name='mobile-notification-mark-read'),
    path('notifications/mark-all-read', MobileNotificationMarkAllReadView.as_view(), name='mobile-notification-mark-all-read'),
    
    # Mobile Location Tracking Endpoints
    path('location/update', MobileLocationUpdateView.as_view(), name='mobile-location-update'),
    path('location/driver/<int:driver_id>', MobileDriverLocationView.as_view(), name='mobile-driver-location'),
    path('location/ride/<int:ride_id>', MobileRideLocationView.as_view(), name='mobile-ride-location'),
    path('drivers/nearby', NearbyDriversView.as_view(), name='mobile-nearby-drivers'),
    
    # Mobile Finance Endpoints - Driver Earnings
    path('finance/driver/daily', MobileDriverDailyEarningsView.as_view(), name='mobile-driver-daily-earnings'),
    path('finance/driver/weekly', MobileDriverWeeklyEarningsView.as_view(), name='mobile-driver-weekly-earnings'),
    path('finance/driver/monthly', MobileDriverMonthlyEarningsView.as_view(), name='mobile-driver-monthly-earnings'),
    path('finance/revenues', MobileRoleRevenueSummaryView.as_view(), name='mobile-role-revenue-summary'),
    
    # Mobile Finance Endpoints - Platform Revenue
    path('finance/platform/total', MobilePlatformTotalRevenueView.as_view(), name='mobile-platform-total-revenue'),
    path('finance/platform/daily', MobilePlatformDailyRevenueView.as_view(), name='mobile-platform-daily-revenue'),
    
    # Mobile Admin Endpoints
    path('admin/drivers', MobileAdminDriversView.as_view(), name='mobile-admin-drivers'),
    path('admin/drivers/<int:driver_id>/validate', MobileAdminDriverValidateView.as_view(), name='mobile-admin-driver-validate'),
    path('admin/drivers/<int:driver_id>/suspend', MobileAdminDriverSuspendView.as_view(), name='mobile-admin-driver-suspend'),
    path('admin/rides', MobileAdminRidesView.as_view(), name='mobile-admin-rides'),
    path('admin/statistics', MobileAdminStatisticsView.as_view(), name='mobile-admin-statistics'),
    path('admin/settings/pricing', MobileAdminSettingsPricingView.as_view(), name='mobile-admin-settings-pricing'),
    path('admin/settings/commission', MobileAdminSettingsCommissionView.as_view(), name='mobile-admin-settings-commission'),
]
