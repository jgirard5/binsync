import os
from pathlib import Path

import dj_database_url
from django.urls import reverse_lazy
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = os.getenv("DEBUG", "False") == "True"
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
REDIS_URL = os.getenv("REDISCLOUD_URL") or os.getenv("REDIS_URL")

if not SECRET_KEY and not DEBUG:
    raise ValueError("No DJANGO_SECRET_KEY. Required in production.")

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
    ".herokuapp.com",
    "b-26-recycling.herokuapp.com",
]
CSRF_TRUSTED_ORIGINS = [
    "https://*.herokuapp.com",
    "https://b-26-recycling.herokuapp.com",
]

if REDIS_URL:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels_redis.core.RedisChannelLayer",
            "CONFIG": {"hosts": [REDIS_URL]},
        }
    }
else:
    CHANNEL_LAYERS = {
        "default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}
    }

# --- Apps ---
INSTALLED_APPS = [
    "apps.core",
    "apps.users",
    "apps.listings",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.google",
    "daphne",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    "django.contrib.humanize",
    "django_cleanup.apps.CleanupConfig",
    "django_icons",
    "widget_tweaks",
    "debug_toolbar",
    "storages",
]

# --- Middleware (WhiteNoise right after SecurityMiddleware) ---
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "debug_toolbar.middleware.DebugToolbarMiddleware",
]

ROOT_URLCONF = "config.urls"

INTERNAL_IPS = [
    "127.0.0.1",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

ASGI_APPLICATION = "config.asgi.application"

WSGI_APPLICATION = "config.wsgi.application"
DEBUG_TOOLBAR_CONFIG = {"SHOW_TEMPLATE_CONTEXT": True}
# --- Database ---
# Uses DATABASE_URL on Heroku; falls back to local sqlite.
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
        ssl_require=not DEBUG,
    )
}

# --- Internationalization ---
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# --- Static files for Heroku (WhiteNoise) ---
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# --- S3 ---
USE_S3_MEDIA = os.getenv("AWS_STORAGE_BUCKET_NAME")

if USE_S3_MEDIA:
    # For Django 4.2+, use STORAGES instead of DEFAULT_FILE_STORAGE
    STORAGES = {
        "default": {
            "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }

    # S3 Configuration
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_STORAGE_BUCKET_NAME = os.getenv("AWS_STORAGE_BUCKET_NAME")
    AWS_S3_REGION_NAME = os.getenv("AWS_S3_REGION_NAME", "us-east-2")
    AWS_DEFAULT_ACL = None  # Use None instead of "private" for better security
    AWS_QUERYSTRING_AUTH = True  # Generates signed URLs
    AWS_S3_SIGNATURE_VERSION = "s3v4"  # Recommended for newer regions

    # Critical: Set the MEDIA_URL to point to S3
    AWS_S3_CUSTOM_DOMAIN = (
        f"{AWS_STORAGE_BUCKET_NAME}.s3.{AWS_S3_REGION_NAME}.amazonaws.com"
    )
    MEDIA_URL = f"https://{AWS_S3_CUSTOM_DOMAIN}/"

else:
    MEDIA_URL = "/media/"
    MEDIA_ROOT = BASE_DIR / "media"

# --- Security behind Heroku’s proxy ---
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

if not DEBUG:
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTHENTICATION_BACKENDS = [
    # Needed to login by username in Django admin, regardless of `allauth`
    "django.contrib.auth.backends.ModelBackend",
    # `allauth` specific authentication methods, such as login by email
    "allauth.account.auth_backends.AuthenticationBackend",
]

# -- Allauth settings ---
SITE_ID = 1
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]
ACCOUNT_EMAIL_VERIFICATION = "none"
ACCOUNT_EMAIL_CONFIRMATION_EXPIRE_DAYS = 3
ACCOUNT_SIGNUP_FORM_CLASS = "apps.users.forms.UserSignupForm"

LOGIN_REDIRECT_URL = reverse_lazy("user_dashboard")
LOGOUT_REDIRECT_URL = reverse_lazy("home")

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

SOCIALACCOUNT_PROVIDERS = {
    "google": {
        "SCOPE": ["profile", "email"],
        "AUTH_PARAMS": {"access_type": "online"},
        "OAUTH_PKCE_ENABLED": True,
        "APP": {
            "client_id": GOOGLE_CLIENT_ID,
            "secret": GOOGLE_CLIENT_SECRET,
            "key": "",
        },
    }
}

SOCIALACCOUNT_AUTO_SIGNUP = False

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
}

DJANGO_ICONS = {
    "ICONS": {
        "info": {"name": "hgi-stroke hgi-information-circle"},
        "trash": {"name": "hgi-stroke hgi-delete-02"},
        "chat": {"name": "hgi-stroke hgi-message-01"},
        "people": {"name": "hgi-stroke hgi-user-group"},
        "flag": {"name": "hgi-stroke hgi-flag-02"},
        "check-circle": {"name": "hgi-stroke hgi-tick-02"},
        "alert-circle": {"name": "hgi-stroke hgi-alert-02"},
        "plus-circle": {"name": "hgi-stroke hgi-plus-sign-circle"},
        "pencil": {"name": "hgi-stroke hgi-pencil-edit-01"},
        "geo-alt": {"name": "hgi-stroke hgi-location-04"},
        "calendar": {"name": "hgi-stroke hgi-calendar-03"},
        "person": {"name": "hgi-stroke hgi-user"},
        "person-check": {"name": "hgi-stroke hgi-user-check-01"},
        "hand-thumbs-up": {"name": "hgi-stroke hgi-thumbs-up"},
        "arrow-left": {"name": "hgi-stroke hgi-arrow-left-01"},
        "undo": {"name": "hgi-stroke hgi-undo"},
        "eye": {"name": "hgi-stroke hgi-view"},
        "eye-slash": {"name": "hgi-stroke hgi-view-off-slash"},
        "reinstate-person": {"name": "hgi-stroke hgi-user-check-02"},
        "suspend-person": {"name": "hgi-stroke hgi-user-minus-01"},
        "more-horizontal-circle": {
            "name": "hgi-stroke hgi-more-horizontal-circle-02"
        },
        "camera-off": {"name": "hgi-stroke hgi-camera-off-01"},
        "logout": {"name": "hgi-stroke hgi-logout-square-01"},
        "clock": {"name": "hgi-stroke hgi-clock-01"},
        "arrow-right-circle": {"name": "hgi-stroke hgi-circle-arrow-right-02"},
        "arrow-left-circle": {"name": "hgi-stroke hgi-circle-arrow-left-02"},
    },
}
