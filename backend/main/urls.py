from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from django.views.generic import RedirectView
from core import web_views

MOBILE_SCHEMA_SETTINGS = {
    'TITLE': 'WEWA Mobile API',
    'DESCRIPTION': 'OpenAPI schema for mobile clients (passenger, driver, mobile admin).',
}

WEB_SCHEMA_SETTINGS = {
    'TITLE': 'WEWA Web/Admin API',
    'DESCRIPTION': 'OpenAPI schema for web dashboard and administration endpoints.',
}

urlpatterns = [
    path('', web_views.landing, name='home'),
    path('auth/<slug:page>/', web_views.auth_page, name='auth-page'),
    path('django-admin/', admin.site.urls),
    path('admin/', RedirectView.as_view(url='/admin/dashboard/', permanent=False), name='admin-console-root'),
    path('admin/<slug:page>/', web_views.admin_page, name='admin-console'),
    path('owner/', RedirectView.as_view(url='/owner/dashboard/', permanent=False), name='owner-console-root'),
    path('owner/<slug:page>/', web_views.owner_page, name='owner-console'),
    
    # Mobile API Documentation
    path('api/mobile/schema/', SpectacularAPIView.as_view(
        urlconf='users.mobile_urls',
        api_version='1.0.0',
        custom_settings=MOBILE_SCHEMA_SETTINGS,
    ), name='mobile-schema'),
    
    path('api/mobile/docs/', SpectacularSwaggerView.as_view(
        url_name='mobile-schema',
        template_name='drf_spectacular/swagger_ui.html',
    ), name='mobile-docs'),
    
    path('api/mobile/redoc/', SpectacularRedocView.as_view(
        url_name='mobile-schema'
    ), name='mobile-redoc'),
    
    # Web/Admin API Documentation
    path('api/web/schema/', SpectacularAPIView.as_view(
        urlconf='main.web_urls',
        api_version='1.0.0',
        custom_settings=WEB_SCHEMA_SETTINGS,
    ), name='web-schema'),
    
    path('api/web/docs/', SpectacularSwaggerView.as_view(
        url_name='web-schema',
        template_name='drf_spectacular/swagger_ui.html',
    ), name='web-docs'),
    
    path('api/web/redoc/', SpectacularRedocView.as_view(
        url_name='web-schema'
    ), name='web-redoc'),
    
    # Combined API Documentation
    path('api/schema/', SpectacularAPIView.as_view(api_version='1.0.0'), name='combined-schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='combined-schema'), name='combined-docs'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='combined-schema'), name='combined-redoc'),
    
    # API Endpoints
    path('api/mobile/', include('users.mobile_urls')),
    path('api/', include('main.web_urls')),
]

# Serve media and static files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
