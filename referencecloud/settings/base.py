from pathlib import Path

import dj_database_url
from decouple import Csv, config

BASE_DIR = Path(__file__).resolve().parent.parent

# ==============================================================================
# FIRST-PARTY SETTINGS
# ==============================================================================
RC_ENVIRONMENT = config("RC_ENVIRONMENT", default="dev")

# this is for the MVP
ASSET_COUNT = 1000

LOGIN_URL = config("LOGIN_URL", default="https://localhost:8000/login")
INVITE_USER_URL = config(
    "INVITE_USER_URL", default="https://localhost:8000/invite-user/"
)
VIMEO_BASE_URL = "https://vimeo.com/api/v2/video"

# list of default thumbnail images that we show on video asset create
DEFAULT_THUMBNAIL_IMAGES = [
    "https://protkd.com/wp-content/uploads/2017/04/default-image.jpg"
]
# ==============================================================================
# CORE SETTINGS
# ==============================================================================

SECRET_KEY = config("SECRET_KEY", default="insecure@referencecloud.settings.local")

DEBUG = config("DEBUG", default=True, cast=bool)

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS", default="0.0.0.0,127.0.0.1,localhost", cast=Csv()
)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    "rest_framework",
    "rest_framework.authtoken",
    "dj_rest_auth",
    "allauth",
    "allauth.account",
    "dj_rest_auth.registration",
    "allauth.socialaccount",
    "referencecloud.apps.auth0_provider",
    "allauth.socialaccount.providers.facebook",
    "allauth.socialaccount.providers.google",
    "allauth.socialaccount.providers.linkedin_oauth2",
    "allauth.socialaccount.providers.twitter",
    "drf_yasg",
    "corsheaders",
    "safedelete",
    "phonenumber_field",
    "django_admin_lightweight_date_hierarchy",
    "django_filters",
    "referencecloud.apps.accounts",
    "referencecloud.apps.core",
    "referencecloud.apps.company",
    "referencecloud.apps.customers",
    "referencecloud.apps.customerassets",
    "referencecloud.apps.referencepages",
    "referencecloud.apps.notifications",
    "solo",
]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

ROOT_URLCONF = "referencecloud.urls"

INTERNAL_IPS = ["127.0.0.1"]

WSGI_APPLICATION = "referencecloud.wsgi.application"

SITE_ID = config("SITE_ID", default=1, cast=int)

# Provider specific settings for dj rest auth/allauth
# for facebook email is verified
# https://stackoverflow.com/questions/11808030/is-a-users-email-address-confirmed-in-facebook-graph-api
SOCIALACCOUNT_PROVIDERS = {
    "auth0_custom_email_verify": {
        "AUTH0_URL": config("AUTH0_URL", default="http://localhost:8000/changeme"),
        # we only ask for the below information from Auth0
        "SCOPE": ["openid", "email", "name"],
    },
    "google": {
        "SCOPE": [
            "profile",
            "email",
        ],
        "AUTH_PARAMS": {
            "access_type": "online",
        },
    },
    "facebook": {
        "METHOD": "js_sdk",
        "SCOPE": ["email"],
        "FIELDS": [
            "id",
            "first_name",
            "last_name",
            "middle_name",
            "name",
            "name_format",
            "picture",
            "short_name",
            "email",
        ],
        "EXCHANGE_TOKEN": True,
        "LOCALE_FUNC": "en_US",
        "VERIFIED_EMAIL": True,
    },
    "linkedin_oauth2": {
        "SCOPE": ["r_basicprofile", "r_emailaddress"],
        "VERIFIED_EMAIL": True,
    },
    "twitter": {"VERIFIED_EMAIL": True},
}

ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_EMAIL_VERIFICATION = "mandatory"
SOCIALACCOUNT_EMAIL_VERIFICATION = "none"
SOCIALACCOUNT_AUTO_SIGNUP = True
# do not need username during signup as we have email
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_AUTHENTICATION_METHOD = "email"

GOOGLE_OAUTH_CALLBACK_URL = config(
    "GOOGLE_OAUTH_CALLBACK_URL", default="http://localhost:8000"
)
# ==============================================================================
# MIDDLEWARE SETTINGS
# ==============================================================================

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ==============================================================================
# TEMPLATES SETTINGS
# ==============================================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# ==============================================================================
# DATABASES SETTINGS
# ==============================================================================

DATABASES = {
    "default": dj_database_url.config(
        default=config(
            "DATABASE_URL",
            default="postgres://referencecloud:referencecloud@db:5432/referencecloud",
        ),
        conn_max_age=600,
    )
}

DATABASES["default"]["ATOMIC_REQUESTS"] = True


# ==============================================================================
# AUTHENTICATION AND AUTHORIZATION SETTINGS
# ==============================================================================
AUTHENTICATION_BACKENDS = [
    # `allauth` specific authentication methods, such as login by e-mail
    "allauth.account.auth_backends.AuthenticationBackend",
    # Needed to login by username in Django admin, regardless of `allauth`
    "django.contrib.auth.backends.ModelBackend",
]

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

AUTH_USER_MODEL = "accounts.User"
# ==============================================================================
# I18N AND L10N SETTINGS
# ==============================================================================

LANGUAGE_CODE = config("LANGUAGE_CODE", default="en-us")

TIME_ZONE = config("TIME_ZONE", default="UTC")

USE_I18N = True

USE_L10N = True

USE_TZ = True

LOCALE_PATHS = [BASE_DIR / "locale"]

CUSTOM_DATE_FORMAT = "%m/%d/%Y"

CUSTOM_TIME_FORMAT = "%H:%M %Z"

# ==============================================================================
# STATIC FILES SETTINGS
# ==============================================================================


STATICFILES_DIRS = [BASE_DIR / "static"]

STATICFILES_FINDERS = (
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
)

ACCOUNT_ADAPTER = "referencecloud.apps.accounts.adapter.CustomAccountAdapter"
SOCIALACCOUNT_ADAPTER = (
    "referencecloud.apps.accounts.adapter.CustomSocialAccountAdapter"
)

DOMAIN_PROTOCOL = "http"
DOMAIN_NAME = "localhost:8000"

# ==============================================================================
# STORAGE SETTINGS, MEDIA FILES SETTINGS
# ==============================================================================

AWS_S3_REGION_NAME = config("AWS_S3_REGION_NAME", default="")
AWS_S3_ENDPOINT_URL = config("AWS_S3_ENDPOINT_URL", default="")
AWS_ACCESS_KEY_ID = config("AWS_ACCESS_KEY_ID", default="")
AWS_SECRET_ACCESS_KEY = config("AWS_SECRET_ACCESS_KEY", default="")
DEFAULT_FILE_STORAGE = "referencecloud.apps.core.custom_storage.PublicMediaStorage"
STATICFILES_STORAGE = "referencecloud.apps.core.custom_storage.StaticStorage"
STATIC_URL = f"https://{AWS_S3_ENDPOINT_URL}/static/"
MEDIA_URL = "{}/{}/".format(AWS_S3_ENDPOINT_URL, "media")


# image paths
USER_PROFILE_BASE_PATH = "user_profile"
LEAD_IMAGE_BASE_PATH = "lead_images"

COMPANY_ASSETS_BASE_PATH = "company"
LOGO_ASSETS_BASE_PATH = "logos"
CASE_STUDY_ASSETS_BASE_PATH = "case_study"
# ==============================================================================
# THIRD-PARTY SETTINGS
# ==============================================================================
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.TokenAuthentication",
    ),
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.LimitOffsetPagination",
}

REST_AUTH_SERIALIZERS = {
    "USER_DETAILS_SERIALIZER": "referencecloud.apps.accounts.serializers.UserDetailSerializer",
}

REST_AUTH_REGISTER_SERIALIZERS = {
    "REGISTER_SERIALIZER": "referencecloud.apps.accounts.serializers.CustomRegistrationSerializer"
}
REST_AUTH_REGISTER_PERMISSION_CLASSES = ("rest_framework.permissions.IsAuthenticated",)


SWAGGER_SETTINGS = {
    "USE_SESSION_AUTH": True,
    "DOC_EXPANSION": "list",
    "APIS_SORTER": "alpha",
    "SECURITY_DEFINITIONS": {
        "API": {
            "in": "header",
            "name": "Authorization",
            "type": "apiKey",
        },
    },
}

# django safe-delete settings
SAFE_DELETE_FIELD_NAME = "deleted_on"
CUSTOM_SAFE_DELETE_FIELD_NAME = "is_active"
