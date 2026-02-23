"""
Main URLs Configuration for WEWA Platform
API v1 with separate mobile and web/admin documentation
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # ========================================
    # Root Redirect to API Documentation
    # ========================================
    path('', RedirectView.as_view(url='/api/docs/', permanent=False), name='root'),
    
    # ========================================
    # API Documentation - Mobile Only
    # ========================================
    path('api/mobile/schema/', SpectacularAPIView.as_view(
        urlconf='users.mobile_urls',
        api_version='1.0.0'
    ), name='mobile-schema'),
    
    path('api/mobile/docs/', SpectacularSwaggerView.as_view(
        url_name='mobile-schema',
        template_name='drf_spectacular/swagger_ui.html',
    ), name='mobile-docs'),
    
    path('api/mobile/redoc/', SpectacularRedocView.as_view(
        url_name='mobile-schema'
    ), name='mobile-redoc'),
    
    # ========================================
    # API Documentation - Web/Admin Only
    # ========================================
    path('api/web/schema/', SpectacularAPIView.as_view(
        urlconf='main.web_urls',
        api_version='1.0.0'
    ), name='web-schema'),
    
    path('api/web/docs/', SpectacularSwaggerView.as_view(
        url_name='web-schema',
        template_name='drf_spectacular/swagger_ui.html',
    ), name='web-docs'),
    
    path('api/web/redoc/', SpectacularRedocView.as_view(
        url_name='web-schema'
    ), name='web-redoc'),
    
    # ========================================
    # API Documentation - Combined (All Endpoints)
    # ========================================
    path('api/schema/', SpectacularAPIView.as_view(api_version='1.0.0'), name='combined-schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='combined-schema'), name='combined-docs'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='combined-schema'), name='combined-redoc'),
    
    # ========================================
    # API Endpoints - Mobile Apps
    # ========================================
    path('api/mobile/', include('users.mobile_urls')),
    
    # ========================================
    # API Endpoints - Web/Admin
    # ========================================
    path('api/', include('main.web_urls')),
]

# Servir les fichiers media et static en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Servir les fichiers media et static en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)