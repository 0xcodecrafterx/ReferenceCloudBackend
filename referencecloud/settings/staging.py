# flake8: noqa

import referencecloud

from .base import *

INSTALLED_APPS += ["anymail"]

# ==============================================================================
# SECURITY SETTINGS
# ==============================================================================

CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True

SECURE_HSTS_SECONDS = 60 * 60 * 24 * 7 * 52  # one year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_SSL_REDIRECT = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SESSION_COOKIE_SECURE = True

# ==============================================================================
# THIRD-PARTY APPS SETTINGS
# ==============================================================================
STATICFILES_STORAGE = "storages.backends.s3boto3.S3StaticStorage"

DEFAULT_FILE_STORAGE = "storages.backends.s3boto3.S3Boto3Storage"

DOMAIN_PROTOCOL = "https"
DOMAIN_NAME = "dev1.referencecloud.com"

# add more as needed
CORS_ALLOWED_ORIGINS = [
    f"{DOMAIN_PROTOCOL}://{DOMAIN_NAME}",
    "https://zealous-tesla-f87bc4.netlify.app",
    "http://localhost:3000",
    "https://referencecloud.netlify.app",
    "https://rcstaging.netlify.app"
]
ALLOWED_HOSTS = [
    "*",
]
# ==============================================================================
# EMAIL SETTINGS
# ==============================================================================
EMAIL_BACKEND = "anymail.backends.sendgrid.EmailBackend"
DEFAULT_FROM_EMAIL = f"contact@{DOMAIN_NAME}"
SERVER_EMAIL = f"admin@{DOMAIN_NAME}"
ANYMAIL = {
    "SENDGRID_API_KEY": config("SENDGRID_API_KEY", default="SENDGRID_API_KEY"),
}

SITE_ID = 2
