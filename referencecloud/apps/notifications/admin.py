from django.contrib import admin

from referencecloud.apps.core.admin import BaseAdmin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(BaseAdmin):
    """CustomerAsset Admin."""

    list_display = ("external_id", "id", "is_active", "reference_page")
