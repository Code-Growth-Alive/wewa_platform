from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import dashboard_view, analytics_view, health_check
from .history_views import (
    UserHistoryViewSet,
    RideHistoryViewSet,
    MotorcycleHistoryViewSet,
    PaymentHistoryViewSet
)

router = DefaultRouter()
router.register(r'history/users', UserHistoryViewSet, basename='user-history')
router.register(r'history/rides', RideHistoryViewSet, basename='ride-history')
router.register(r'history/motorcycles', MotorcycleHistoryViewSet, basename='motorcycle-history')
router.register(r'history/payments', PaymentHistoryViewSet, basename='payment-history')

urlpatterns = [
    path('dashboard/', dashboard_view, name='dashboard'),
    path('analytics/', analytics_view, name='analytics'),
    path('health/', health_check, name='health-check'),
    path('', include(router.urls)),
]