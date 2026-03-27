from pathlib import Path
from decouple import config
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-this-in-production')
DEBUG = config('DEBUG', default=True, cast=bool)

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'django_filters',
    'drf_spectacular',
    'django_celery_beat',  # Celery Beat periodic tasks
    'simple_history',  # History tracking
    
    # Local apps
    'users',
    'rides',
    'payments',
    'motorcycles',
    'notifications',
    'core',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'simple_history.middleware.HistoryRequestMiddleware',  # Track user changes
]

ROOT_URLCONF = 'main.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# Database - SQLite for testing/development
DATABASES = {
    'default': {    
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Auth
AUTH_USER_MODEL = 'users.User'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',  # Django default - uses USERNAME_FIELD (phone)
    'users.backends.EmailAuthBackend',  # Email-based auth for API
    'users.backends.PhoneAuthBackend',  # Phone-based auth fallback
]

# REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
        'rest_framework.parsers.FormParser',
        'rest_framework.parsers.MultiPartParser',
    ],
}

# JWT Settings
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
}

# Swagger Settings for API v3 - Professional Documentation
SPECTACULAR_SETTINGS = {
    'TITLE': 'WEWA Platform API',
    'DESCRIPTION': '''
    WEWA - Plateforme de taxi-moto et livraison en ligne
    
    ## Description Générale
    API REST complète pour la gestion d'une plateforme de transport par taxi-moto et livraison.
    
    ## Couches Supportées
    
    ### 🎯 Web/Admin API (`/api/`)
    Interface destinée aux administrateurs, propriétaires de véhicules et gestionnaires de flotte.
    Accès complet aux tableaux de bord, statistiques et gestion opérationnelle.
    
    ### 📱 Mobile API (`/api/mobile/`)
    Interface optimisée pour les applications mobiles (conducteurs, clients, admins mobiles).
    Endpoints spécialisés pour chaque rôle avec données allégées et géolocalisation.
    
    ## Authentification
    - Bearer Token JWT - Obtenu via `/auth/login` ou `/auth/register`
    - Access Token: Valable 1 heure
    - Refresh Token: Valable 7 jours
    
    ## Rôles Utilisateurs
    - **CUSTOMER**: Client (passager)
    - **DRIVER**: Conducteur de taxi-moto
    - **OWNER**: Propriétaire de véhicule/flotte
    - **ADMIN**: Administrateur système
    
    ## Structure des Réponses
    
    ### Succès
    ```json
    {
        "data": {...},
        "message": "Success message"
    }
    ```
    
    ### Erreur
    ```json
    {
        "error": "Error message",
        "details": {...}
    }
    ```
    ''',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'SERVE_PERMISSIONS': ['rest_framework.permissions.AllowAny'],
    
    # Schema generation settings
    'COMPONENT_SPLIT_REQUEST': True,
    'COMPONENT_NO_READ_ONLY_REQUIRED': True,
    'SCHEMA_PATH_PREFIX': '/api/',
    
    # Method name mapping
    'SCHEMA_COERCE_METHOD_NAMES': {
        'retrieve': 'get',
        'list': 'list',
        'create': 'create',
        'update': 'update',
        'partial_update': 'patch',
        'destroy': 'delete',
    },
    
    # Swagger UI Settings
    'SWAGGER_UI_SETTINGS': {
        'deepLinking': True,
        'persistAuthorization': True,
        'displayOperationId': True,
        'filter': True,
        'tryItOutEnabled': True,
        'supportedSubmitMethods': ['get', 'post', 'put', 'delete', 'patch'],
        'docExpansion': 'list',
        'defaultModelsExpandDepth': 1,
        'presets': [
            'swaggerui/dist/swagger-ui.js',
            'swaggerui/dist/swagger-ui-standalone-preset.js'
        ]
    },
    
    # ReDoc Settings
    'REDOC_SETTINGS': {
        'hideDownloadButton': False,
        'expandSingleSchemaField': True,
        'nativeScrollbars': True
    },
    
    # Security & Authorization
    'SECURITY': [{'Bearer': []}],
    'APPEND_COMPONENTS': {
        'securitySchemes': {
            'Bearer': {
                'type': 'http',
                'scheme': 'bearer',
                'bearerFormat': 'JWT',
                'description': 'JWT Bearer token from /auth/login endpoint - Format: Bearer <token>',
            }
        }
    },
    
    # Comprehensive Tag Organization by Domain
    'TAGS': [
        # ========== AUTHENTICATION ==========
        {
            'name': 'Authentication - Web/Admin',
            'description': '''Administration and web platform authentication
            - User registration (all roles supported)
            - Admin/Owner login
            - Password management
            - Token refresh'''
        },
        {
            'name': 'Authentication - Mobile',
            'description': '''Mobile applications authentication
            - Register new user (mobile optimized)
            - Login (all mobile roles)
            - OTP verification
            - Password recovery'''
        },
        
        # ========== WEB/ADMIN USER MANAGEMENT ==========
        {
            'name': 'User Management - Core',
            'description': 'User CRUD operations, profiles, and verification'
        },
        {
            'name': 'User Management - Admin Functions',
            'description': 'Admin verification, user statistics, and administrative controls'
        },
        {
            'name': 'User Management - Profile',
            'description': 'User profile management, notifications, and personal settings'
        },
        
        # ========== MOBILE USER ENDPOINTS ==========
        {
            'name': 'Mobile - Passenger (Customer)',
            'description': '''Passenger/customer mobile endpoints
            - Profile management
            - Trip history and statistics
            - Emergency alerts
            - Photo uploads'''
        },
        {
            'name': 'Mobile - Driver',
            'description': '''Driver mobile endpoints
            - Driver profile and status
            - Document uploads
            - Availability toggle
            - Ride requests management
            - Driver activities and earnings'''
        },
        {
            'name': 'Mobile - Admin',
            'description': 'Mobile admin dashboard and settings'
        },
        
        # ========== RIDES & DELIVERIES ==========
        {
            'name': 'Rides - Management (Web/Admin)',
            'description': 'CRUD operations for rides - admin and web access'
        },
        {
            'name': 'Rides - Mobile Operations',
            'description': '''Mobile ride operations
            - Create ride request
            - View active rides
            - Accept/Start/Complete rides
            - Ride history
            - Rating and feedback'''
        },
        {
            'name': 'Deliveries - Management',
            'description': 'Delivery operations and tracking'
        },
        
        # ========== LOCATION & TRACKING ==========
        {
            'name': 'Location Services',
            'description': '''Real-time location management
            - Update driver location
            - Track active rides
            - Driver location query'''
        },
        
        # ========== MOTORCYCLES & FLEET ==========
        {
            'name': 'Motorcycles - CRUD',
            'description': 'Motorcycle registration and management'
        },
        {
            'name': 'Motorcycles - Fleet Management',
            'description': 'Fleet operations, assignments, and statistics'
        },
        {
            'name': 'Motorcycles - Maintenance',
            'description': 'Maintenance scheduling, tracking, and alerts'
        },
        
        # ========== PAYMENTS & PRICING ==========
        {
            'name': 'Pricing & Estimates',
            'description': '''Dynamic pricing calculation
            - Price estimation for rides
            - Distance-based pricing
            - Dynamic demand pricing'''
        },
        {
            'name': 'Payments - Transactions',
            'description': 'Payment processing and transaction management'
        },
        {
            'name': 'Payments - Revenue & Earnings',
            'description': '''Revenue and earning reports
            - Driver earnings (daily, weekly, monthly)
            - Platform revenue
            - Commission tracking'''
        },
        {
            'name': 'Payments - Mobile Finance',
            'description': 'Mobile-specific financial endpoints for drivers and platform'
        },
        {
            'name': 'Payments - Configuration',
            'description': 'Pricing configuration and business rules management'
        },
        
        # ========== NOTIFICATIONS & MESSAGING ==========
        {
            'name': 'Notifications - Core',
            'description': 'Push notifications and in-app notifications'
        },
        {
            'name': 'Notifications - Messaging',
            'description': 'Direct user-to-user messaging and conversations'
        },
        {
            'name': 'Notifications - SOS & Alerts',
            'description': 'Emergency SOS alerts and safety features'
        },
        {
            'name': 'Notifications - Ratings & Feedback',
            'description': 'User ratings, reviews, and feedback system'
        },
        
        # ========== HISTORY & AUDIT ==========
        {
            'name': 'History & Audit Trail',
            'description': 'Historical records and audit logs for compliance'
        },
        
        # ========== SYSTEM & HEALTH ==========
        {
            'name': 'System - Health & Dashboard',
            'description': 'System health checks and analytics dashboards'
        },
    ],
    
    # Additional configuration
    'ENUM_NAME_MAPPING': {
        'UserRoleEnum': 'Role',
        'RideStatusEnum': 'RideStatus',
        'PaymentStatusEnum': 'PaymentStatus',
    },
    
    'PREPROCESSING_HOOKS': [
        'main.swagger_hooks.preprocess_schema_enum',
    ],
    
    # Show operation IDs in documentation
    'SHOW_OPERATION_IDS': True,
    'SHOW_OPERATION_PARAMETERS': True,
}


# CORS
CORS_ALLOW_ALL_ORIGINS = True
# CORS_ALLOWED_ORIGINS = '*'
CORS_ALLOW_CREDENTIALS = True

# Internationalization
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Kinshasa'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ==============================================================================
# GOOGLE MAPS API CONFIGURATION
# ==============================================================================

# Google Maps API Key for distance calculation and geocoding
GOOGLE_MAPS_API_KEY = config('AIzaSyArNY5qk0ow-DIjmbxnhTgqTcCNuSt7TWg', default='AIzaSyArNY5qk0ow-DIjmbxnhTgqTcCNuSt7TWg')


# ==============================================================================
# REVENUE SPLIT CONFIGURATION
# ==============================================================================

# Revenue split percentages (must sum to 100)
DRIVER_REVENUE_PERCENTAGE = 75   # 75% for driver
OWNER_REVENUE_PERCENTAGE = 15    # 15% for vehicle owner
PLATFORM_REVENUE_PERCENTAGE = 10 # 10% for platform commission


# ==============================================================================
# CELERY CONFIGURATION
# ==============================================================================

# Redis configuration
# For local development, use default Redis port 6379 without password
# For production (cPanel), set these in environment variables
REDIS_HOST = config('REDIS_HOST', default='127.0.0.1')
REDIS_PORT = config('REDIS_PORT', default='6379')  # Changed from 45459 to default port
REDIS_PASSWORD = config('REDIS_PASSWORD', default='')  # Empty for local development
REDIS_DB = config('REDIS_DB', default='0')

# Build Redis URL with or without authentication
if REDIS_PASSWORD:
    REDIS_URL = f'redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}'
else:
    REDIS_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}'

CELERY_BROKER_URL = config('CELERY_BROKER_URL', default=REDIS_URL)
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default=REDIS_URL)
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Africa/Kinshasa'
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30 minutes
CELERY_TASK_SOFT_TIME_LIMIT = 25 * 60  # 25 minutes
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# Celery Beat (Periodic Tasks)
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'


# ==============================================================================
# NOTIFICATION SERVICES CONFIGURATION
# ==============================================================================

# Twilio SMS - NOT USED FOR NOW
# TWILIO_ACCOUNT_SID = config('TWILIO_ACCOUNT_SID', default='')
# TWILIO_AUTH_TOKEN = config('TWILIO_AUTH_TOKEN', default='')
# TWILIO_PHONE_NUMBER = config('TWILIO_PHONE_NUMBER', default='')

# Firebase Cloud Messaging - NOT USED FOR NOW
# FIREBASE_CREDENTIALS_PATH = config('FIREBASE_CREDENTIALS_PATH', default='')


# ==============================================================================
# LOGGING CONFIGURATION
# ==============================================================================

# Create logs directory if it doesn't exist
LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{levelname}] {asctime} {name} {module} {process:d} {thread:d} - {message}',
            'style': '{',
        },
        'simple': {
            'format': '[{levelname}] {asctime} - {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
            'level': 'INFO',
        },
        'file_all': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'all.log',
            'maxBytes': 1024 * 1024 * 10,  # 10 MB
            'backupCount': 5,
            'formatter': 'verbose',
        },
        'file_error': {
            'level': 'ERROR',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'errors.log',
            'maxBytes': 1024 * 1024 * 10,  # 10 MB
            'backupCount': 5,
            'formatter': 'verbose',
        },
        'file_celery': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'celery.log',
            'maxBytes': 1024 * 1024 * 10,  # 10 MB
            'backupCount': 3,
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file_all'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file_all', 'file_error'],
            'level': 'INFO',
            'propagate': False,
        },
        'django.request': {
            'handlers': ['console', 'file_error'],
            'level': 'ERROR',
            'propagate': False,
        },
        'django.server': {
            'handlers': ['console', 'file_all'],
            'level': 'INFO',
            'propagate': False,
        },
        'celery': {
            'handlers': ['console', 'file_celery'],
            'level': 'INFO',
            'propagate': False,
        },
        'celery.task': {
            'handlers': ['console', 'file_celery'],
            'level': 'INFO',
            'propagate': False,
        },
        # Your app loggers
        'users': {
            'handlers': ['console', 'file_all', 'file_error'],
            'level': 'INFO',
            'propagate': False,
        },
        'rides': {
            'handlers': ['console', 'file_all', 'file_error'],
            'level': 'INFO',
            'propagate': False,
        },
        'payments': {
            'handlers': ['console', 'file_all', 'file_error'],
            'level': 'INFO',
            'propagate': False,
        },
        'motorcycles': {
            'handlers': ['console', 'file_all', 'file_error'],
            'level': 'INFO',
            'propagate': False,
        },
        'notifications': {
            'handlers': ['console', 'file_all', 'file_error'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
