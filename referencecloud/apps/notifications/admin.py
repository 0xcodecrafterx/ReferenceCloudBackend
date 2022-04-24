from django.contrib import admin

from .models import Notification

from referencecloud.apps.core.admin import BaseAdmin


@admin.register(Notification)
class NotificationAdmin(BaseAdmin):
    """CustomerAsset Admin."""

    list_display = ("external_id", "id", "is_active", "reference_page")
