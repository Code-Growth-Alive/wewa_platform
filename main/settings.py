from pathlib import Path
from decouple import config
import os

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = config('DEBUG', default=False, cast=bool)

SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-this-in-production')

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
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'django_filters',
    'drf_spectacular',
    'django_q',  # Django-Q task queue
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

CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG

ROOT_URLCONF = 'main.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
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
    'ACCESS_TOKEN_LIFETIME': timedelta(days=365),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=365),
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

# OpenAPI / Swagger configuration
SPECTACULAR_SETTINGS = {
    'TITLE': 'WEWA Platform API',
    'DESCRIPTION': (
        'REST API for WEWA ride-hailing and delivery services.\n\n'
        'Documentation is split into:\n'
        '- Mobile API: endpoints under /api/mobile/\n'
        '- Web/Admin API: endpoints under /api/\n\n'
        'Authentication: Bearer JWT.\n'
        'Use: Authorization: Bearer <access_token>'
    ),
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'SERVE_PERMISSIONS': ['rest_framework.permissions.AllowAny'],
    'SCHEMA_PATH_PREFIX': r'/api',
    'COMPONENT_SPLIT_REQUEST': True,
    'COMPONENT_NO_READ_ONLY_REQUIRED': True,
    'SORT_OPERATIONS': True,
    'SORT_OPERATION_PARAMETERS': True,
    'SWAGGER_UI_SETTINGS': {
        'deepLinking': True,
        'persistAuthorization': True,
        'displayOperationId': True,
        'filter': True,
        'docExpansion': 'list',
        'defaultModelsExpandDepth': 1,
        'defaultModelExpandDepth': 1,
        'tryItOutEnabled': True,
    },
    'REDOC_SETTINGS': {
        'hideDownloadButton': False,
    },
    'SECURITY': [{'BearerAuth': []}],
    'APPEND_COMPONENTS': {
        'securitySchemes': {
            'BearerAuth': {
                'type': 'http',
                'scheme': 'bearer',
                'bearerFormat': 'JWT',
                'description': 'JWT access token from authentication endpoints.',
            }
        }
    },
    'POSTPROCESSING_HOOKS': [
        'main.schema.cleanup_tags_postprocessing_hook',
    ],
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
STATIC_URL = '/static/'
#STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ==============================================================================
# GOOGLE MAPS API CONFIGURATION
# ==============================================================================

# Google Maps API Key for distance calculation and geocoding
GOOGLE_MAPS_API_KEY = config('GOOGLE_MAPS_API_KEY', default='')


# ==============================================================================
# REVENUE SPLIT CONFIGURATION
# ==============================================================================

# Revenue split percentages (must sum to 100)
DRIVER_REVENUE_PERCENTAGE = 75   # 75% for driver
OWNER_REVENUE_PERCENTAGE = 15    # 15% for vehicle owner
PLATFORM_REVENUE_PERCENTAGE = 10 # 10% for platform commission


# ==============================================================================
# DJANGO-Q CONFIGURATION
# ==============================================================================

# Redis configuration
# For local development, use default Redis port 6379 without password
# For production (cPanel), set these in environment variables
REDIS_HOST = config('REDIS_HOST', default='127.0.0.1')
REDIS_PORT = config('REDIS_PORT', default='6379')
REDIS_PASSWORD = config('REDIS_PASSWORD', default='')
REDIS_DB = config('REDIS_DB', default='0')

# Build Redis URL with or without authentication
if REDIS_PASSWORD:
    REDIS_URL = f'redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}'
else:
    REDIS_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}'

# Django-Q Configuration for cPanel Shared Hosting
# ===================================================
# Production Configuration:
# - Single worker (not 4) for cPanel shared hosting environments
# - Cron job triggers via flock to prevent concurrent execution
# - Redis DB 0 for queue, DB 1 for cache
# - flock locking prevents duplicate workers on cron restart
Q_CLUSTER = {
    'name': 'wewa_platform',
    'workers': 1,  # cPanel: single worker only
    'timeout': 90,  # 90 seconds per task (shorter for cPanel stability)
    'retry': 120,  # retry failed tasks after 120 seconds
    'queue_limit': 50,
    'django_redis': 'default',  # uses CACHES['default'] for result storage
    'redis': {
        'host': REDIS_HOST,
        'port': int(REDIS_PORT),
        'db': 0,  # Separate DB for queue
        'password': REDIS_PASSWORD if REDIS_PASSWORD else None,
    },
    'save_limit': 250,
    'orm': 'default',
    'catch_up': False,  # Don't catch up missed scheduled tasks
    'max_attempts': 3,  # Retry failed tasks up to 3 times
    'log_level': 'INFO',
    'ack_failures': True,  # Acknowledge failures to prevent requeue loops
    'task_attempt_count': 0,
    'bulk': 10,
    'result_expires': 500,  # Store results for 500 minutes
    'sync': False,  # Run asynchronously (not blocking)
    'secret_key': SECRET_KEY,
}

# Cache configuration for Django-Q and caching
# Uses Redis DB 1 (separate from queue DB 0)
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': f'redis://{REDIS_HOST}:{REDIS_PORT}/1',  # DB 1 for cache
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'CONNECTION_POOL_KWARGS': {
                'password': REDIS_PASSWORD if REDIS_PASSWORD else None,
                'max_connections': 50,
                'retry_on_timeout': True,
            },
            'IGNORE_EXCEPTIONS': False,  # Fail fast if Redis is down
        }
    }
}


# ==============================================================================
# NOTIFICATION SERVICES CONFIGURATION
# ==============================================================================

TWILIO_ACCOUNT_SID = config('TWILIO_ACCOUNT_SID', default='')
TWILIO_AUTH_TOKEN = config('TWILIO_AUTH_TOKEN', default='')
TWILIO_PHONE_NUMBER = config('TWILIO_PHONE_NUMBER', default='')
BYPASS_OTP = config('BYPASS_OTP', default=False, cast=lambda v: str(v).lower() in ('true', '1', 'yes'))
SMS_NOTIFICATION_TYPES = config(
    'SMS_NOTIFICATION_TYPES',
    default='DRIVER_ARRIVED,RIDE_ACCEPTED,RIDE_CANCELLED',
    cast=lambda value: [item.strip() for item in value.split(',') if item.strip()]
)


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
        'file_qcluster': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'qcluster.log',
            'maxBytes': 1024 * 1024 * 10,  # 10 MB
            'backupCount': 5,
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
        'django_q': {
            'handlers': ['console', 'file_qcluster'],
            'level': 'INFO',
            'propagate': False,
        },
        'django_q.cluster': {
            'handlers': ['console', 'file_qcluster'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'django_q.tasks': {
            'handlers': ['console', 'file_qcluster'],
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


# ==============================================================================
# FLEXPAY PAYMENT GATEWAY CONFIGURATION
# ==============================================================================

# FlexPaie API Token (obtained from FlexPaie)
# Format: Bearer token from https://marchand.flexpay.cd dashboard
FLEXPAY_API_TOKEN = config(
    'FLEXPAY_API_TOKEN',
    default=''
)

# FlexPaie Merchant Information
FLEXPAY_MERCHANT_ID = config('FLEXPAY_MERCHANT_ID', default='')
FLEXPAY_MERCHANT_KEY = config('FLEXPAY_MERCHANT_KEY', default='')
FLEXPAY_ENVIRONMENT = config('FLEXPAY_ENVIRONMENT', default='sandbox')
FLEXPAY_SANDBOX_AUTO_SUCCESS = config('FLEXPAY_SANDBOX_AUTO_SUCCESS', default=True, cast=bool)

# FlexPay Remote Server Configuration (for pyflexpay SDK)
FLEXPAY_REMOTE_HOST = config('FLEXPAY_REMOTE_HOST', default='backend.flexpay.cd')
FLEXPAY_REMOTE_PORT = config('FLEXPAY_REMOTE_PORT', default=443, cast=int)
FLEXPAY_USE_SSL = config('FLEXPAY_USE_SSL', default=True, cast=bool)
FLEXPAY_CALLBACK_URL = config('FLEXPAY_CALLBACK_URL', default='')

# Base URL for callback/redirect after payment
SITE_URL = config('SITE_URL', default='http://localhost:8000')

# Payment Gateway Selection (can be extended for multiple gateways)
PAYMENT_GATEWAY = config('PAYMENT_GATEWAY', default='flexpay')  # Options: 'flexpay', 'stripe', etc.
