from django.contrib import admin

from referencecloud.apps.core.admin import BaseAdmin

from .models import Company


@admin.register(Company)
class CompanyAdmin(BaseAdmin):
    """Company Admin."""

    list_display = ("external_id", "id", "name")
    list_filter = ("is_active",)
    search_fields = ("name", "external_id")
    readonly_fields = ("id", "external_id", "created_at", "updated_at", "deleted_on")
