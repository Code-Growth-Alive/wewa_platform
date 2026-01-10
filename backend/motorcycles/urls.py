from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MotorcycleViewSet, FleetManagementViewSet, MaintenanceViewSet

router = DefaultRouter()
router.register(r'motorcycles', MotorcycleViewSet, basename='motorcycle')
router.register(r'fleet', FleetManagementViewSet, basename='fleet')
router.register(r'maintenance', MaintenanceViewSet, basename='maintenance')


urlpatterns = [
    path('', include(router.urls)),
]
