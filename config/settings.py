# config/settings.py

"""
Django settings for config project.
"""

from pathlib import Path
import os
from datetime import timedelta
from dotenv import load_dotenv

# Build paths
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# ==================== SECURITY ====================
SECRET_KEY = os.getenv("SECRET_KEY", "temporary-development-secret-key")
DEBUG = os.getenv("DEBUG", "True") == "True"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
    if host.strip()
]

# ==================== CSRF & SESSIONS ====================
CSRF_COOKIE_NAME = 'csrftoken'
CSRF_COOKIE_SECURE = False
CSRF_COOKIE_HTTPONLY = False  # False для чтения JS
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_USE_SESSIONS = False

CSRF_TRUSTED_ORIGINS = [
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'http://0.0.0.0:8000',
]

SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_HTTPONLY = True

# ==================== AUTH ====================
AUTH_USER_MODEL = 'core.CustomUser'

# ==================== APPLICATION ====================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    'core.apps.CoreConfig',
    
    # --- Сторонние приложения ---
    'rest_framework',                    # Django REST Framework
    'rest_framework_simplejwt',          # JWT-аутентификация
    'rest_framework_simplejwt.token_blacklist',  # Чёрный список токенов
    
    'api',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'core.middleware.SecurityLoggingMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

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

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# ==================== DATABASE ====================
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME", "ai_decision_system"),
        "USER": os.getenv("DB_USER", "ai_user"),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", "localhost"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}

# ==================== PASSWORD VALIDATION ====================
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
        'OPTIONS': {
            'max_similarity': 0.7,  # Пароль не должен быть похож на username/email
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 8,  # Минимум 8 символов
        }
    },
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ==================== INTERNATIONALIZATION ====================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Europe/Moscow'
USE_I18N = True
USE_TZ = True

# ==================== STATIC & MEDIA ====================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "chats"
LOGOUT_REDIRECT_URL = "login"

# ==================== REST FRAMEWORK ====================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [

        'api.v1.authentication.JWTAuthenticationFromHeader',   # Основной
        'api.v1.authentication.JWTAuthenticationFromCookie',   # Для PWA
        'rest_framework.authentication.SessionAuthentication',

    ],

    'DEFAULT_PERMISSION_CLASSES': (

        'rest_framework.permissions.IsAuthenticated',

    ),


    'EXCEPTION_HANDLER':
        'api.v1.exceptions.custom_exception_handler',


    'DEFAULT_RENDERER_CLASSES': [

        'rest_framework.renderers.JSONRenderer',

    ],
    
    # --- Пагинация ---
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'MAX_PAGE_SIZE': 100,
    
    # --- Троттлинг (ограничение запросов) ---
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',   # Для анонимов
        'rest_framework.throttling.UserRateThrottle',   # Для авторизованных
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',    # 100 запросов в час для анонимов
        'user': '1000/hour',   # 1000 запросов в час для пользователей
    },
}

# ==================== SIMPLE JWT ====================
SIMPLE_JWT = {
    # --- Время жизни токенов ---
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=30),
    
    # --- Ротация токенов ---
    'ROTATE_REFRESH_TOKENS': True,       # После обновления access — новый refresh
    'BLACKLIST_AFTER_ROTATION': True,    # Старый refresh — в чёрный список
    
    # --- Заголовки ---
    'AUTH_HEADER_TYPES': ('Bearer',),    # Authorization: Bearer <token>
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    
    # --- Куки (для HTML-страниц) ---
    'AUTH_COOKIE_REFRESH': 'refresh_token',
    'AUTH_COOKIE_SECURE': not DEBUG,     # В продакшене — только HTTPS
    'AUTH_COOKIE_HTTP_ONLY': True,       # JavaScript не читает (защита от XSS)
    'AUTH_COOKIE_PATH': '/',
    'AUTH_COOKIE_SAMESITE': 'Strict',    # Кука не уходит на другие сайты
    
    # --- Подпись ---
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'ALGORITHM': 'HS256',
    
    # --- ID пользователя ---
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    
    # --- Claims (дополнительные данные в токене) ---
    'TOKEN_TYPE_CLAIM': 'token_type',
    'JTI_CLAIM': 'jti',
    
    # --- Слайд-токены (для бесшовного обновления) ---
    'SLIDING_TOKEN_LIFETIME': timedelta(minutes=5),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=1),
}

# ==================== LOGGING ====================
# Создаём папку для логов
LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'detailed': {
            'format': '[{levelname}] {asctime} | {name} | {message}',
            'style': '{',
        },
        'access': {
            'format': '{asctime} | {levelname} | IP: {client_ip} | {method} {path} | Status: {status_code} | Size: {size}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'django.log',
            'maxBytes': 1024 * 1024 * 10,
            'backupCount': 10,
            'formatter': 'detailed',
        },
        'security': {
            'level': 'WARNING',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'security.log',
            'maxBytes': 1024 * 1024 * 10,
            'backupCount': 5,
            'formatter': 'detailed',
        },
        'suspicious': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'suspicious.log',
            'maxBytes': 1024 * 1024 * 5,
            'backupCount': 5,
            'formatter': 'access',
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'detailed',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
        'django.request': {
            'handlers': ['file', 'security'],
            'level': 'WARNING',
            'propagate': False,
        },
        'django.security': {
            'handlers': ['security'],
            'level': 'WARNING',
            'propagate': False,
        },
        'suspicious': {
            'handlers': ['suspicious'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

if not DEBUG:
    # Перенаправление HTTP → HTTPS
    SECURE_SSL_REDIRECT = True
    
    # Куки сессии только через HTTPS
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    
    # Защита от XSS (браузер не выполняет подозрительные скрипты)
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    
    # HTTP Strict Transport Security
    SECURE_HSTS_SECONDS = 31536000  # 1 год
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    
    # Куки только для этого же сайта
    SESSION_COOKIE_SAMESITE = 'Strict'
    CSRF_COOKIE_SAMESITE = 'Strict'

# ==================== MISC ====================
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# Для продакшена используем Redis:
# CACHES = {
#     'default': {
#         'BACKEND': 'django.core.cache.backends.redis.RedisCache',
#         'LOCATION': os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379/1'),
#     }
# }


# ──────────────────────────────────────────────────────────────────────────
# 16. ДОПОЛНИТЕЛЬНЫЕ НАСТРОЙКИ
# ──────────────────────────────────────────────────────────────────────────

# ID поля по умолчанию для новых моделей
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Длина поля в моделях (для CharField без max_length)
DEFAULT_CHAR_FIELD_MAX_LENGTH = 255

# Таймаут для внешних запросов (если есть интеграции)
REQUEST_TIMEOUT = 30  # секунд

# Максимальная длина сообщения в чате
MAX_MESSAGE_LENGTH = 4096

# Количество сообщений на страницу в чате
MESSAGES_PER_PAGE = 50