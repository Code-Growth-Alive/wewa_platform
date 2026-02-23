"""
Main URLs Configuration for WEWA Platform
API v3 with separate mobile and web/admin documentation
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
    path('', RedirectView.as_view(url='/api/v3/docs/', permanent=False), name='root'),
    
    # ========================================
    # API v3 - Mobile Documentation
    # ========================================
    path('api/v3/mobile/schema/', SpectacularAPIView.as_view(
        urlconf='users.mobile_urls',
        api_version='3.0.0'
    ), name='mobile-schema-v3'),
    
    path('api/v3/mobile/docs/', SpectacularSwaggerView.as_view(
        url_name='mobile-schema-v3',
        template_name='drf_spectacular/swagger_ui.html',
    ), name='mobile-docs-v3'),
    
    path('api/v3/mobile/redoc/', SpectacularRedocView.as_view(
        url_name='mobile-schema-v3'
    ), name='mobile-redoc-v3'),
    
    # ========================================
    # API v3 - Web/Admin Documentation
    # ========================================
    path('api/v3/web/schema/', SpectacularAPIView.as_view(
        urlconf='main.web_urls',
        api_version='3.0.0'
    ), name='web-schema-v3'),
    
    path('api/v3/web/docs/', SpectacularSwaggerView.as_view(
        url_name='web-schema-v3',
        template_name='drf_spectacular/swagger_ui.html',
    ), name='web-docs-v3'),
    
    path('api/v3/web/redoc/', SpectacularRedocView.as_view(
        url_name='web-schema-v3'
    ), name='web-redoc-v3'),
    
    # ========================================
    # API v3 Combined Documentation (All Endpoints)
    # ========================================
    path('api/v3/schema/', SpectacularAPIView.as_view(api_version='3.0.0'), name='combined-schema-v3'),
    path('api/v3/docs/', SpectacularSwaggerView.as_view(url_name='combined-schema-v3'), name='combined-docs-v3'),
    path('api/v3/redoc/', SpectacularRedocView.as_view(url_name='combined-schema-v3'), name='combined-redoc-v3'),
    
    # ========================================
    # Legacy API Documentation (v2 - backward compatibility)
    # ========================================
    path('api/schema/', SpectacularAPIView.as_view(api_version='2.0.0'), name='schema-legacy'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema-legacy'), name='swagger-ui-legacy'),
    
    # ========================================
    # API v3 Endpoints - Mobile
    # ========================================
    path('api/v3/mobile/', include('users.mobile_urls')),
    
    # ========================================
    # API v3 Endpoints - Web/Admin
    # ========================================
    path('api/v3/', include('main.web_urls')),
    
    # ========================================
    # Legacy API Endpoints (v2 - backward compatibility)
    # ========================================
    path('api/mobile/', include('users.mobile_urls')),  # Legacy mobile
    path('api/auth/', include('users.urls')),
    path('api/', include('motorcycles.urls')),
    path('api/', include('rides.urls')),
    path('api/', include('core.urls')),
    path('api/', include('payments.urls')),
    path('api/', include('notifications.urls')),
]

# Servir les fichiers media et static en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)