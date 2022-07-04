# flake8: noqa
import socket

from .base import *

import os

import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

import referencecloud

INSTALLED_APPS += ["debug_toolbar", "anymail"]

MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")

# to enable it inside of docker
hostname, _, ips = socket.gethostbyname_ex(socket.gethostname())
INTERNAL_IPS = [ip[:-1] + "1" for ip in ips] + ["127.0.0.1", "10.0.2.2"]

ALLOWED_HOSTS = ["*"]
# For demo purposes only. Use a white list in the real world in production.py
CORS_ORIGIN_ALLOW_ALL = True

SITE_ID = 3
# ==============================================================================
# EMAIL SETTINGS
# ==============================================================================
EMAIL_BACKEND = "anymail.backends.sendgrid.EmailBackend"

DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL")
SERVER_EMAIL = os.environ.get("SERVER_EMAIL")
ANYMAIL = {
    "SENDGRID_API_KEY": config("SENDGRID_API_KEY", default="SENDGRID_API_KEY"),
}

sentry_sdk.init(
    dsn=config("SENTRY_DSN", default=""),
    environment=RC_ENVIRONMENT,
    integrations=[DjangoIntegration()],
)

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR.parent.parent / "media"
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR.parent.parent / "static"

DEFAULT_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"
STATICFILES_STORAGE = "django.contrib.staticfiles.storage.StaticFilesStorage"