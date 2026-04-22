from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PaymentViewSet, RevenueViewSet, PricingViewSet, 
    PricingConfigViewSet, PriceEstimateViewSet
)
from .flexpay_views import FlexPayPaymentViewSet

router = DefaultRouter()
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'payments/flexpay', FlexPayPaymentViewSet, basename='flexpay-payment')
router.register(r'revenues', RevenueViewSet, basename='revenue')
router.register(r'pricing', PricingViewSet, basename='pricing')
router.register(r'pricing-configs', PricingConfigViewSet, basename='pricing-config')

# Endpoint d'estimation simple pour Flutter
router.register(r'estimate', PriceEstimateViewSet, basename='estimate')

urlpatterns = [
    path('', include(router.urls)),
]
