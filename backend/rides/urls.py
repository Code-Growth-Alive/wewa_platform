from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RideViewSet, DeliveryViewSet

router = DefaultRouter()
router.register(r'rides', RideViewSet, basename='ride')
router.register(r'deliveries', DeliveryViewSet, basename='delivery')

urlpatterns = [
    path('', include(router.urls)),
]