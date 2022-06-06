from django.contrib import admin

from referencecloud.apps.core.admin import BaseAdmin

from .models import Company, CompanyIndustry


@admin.register(Company)
class CompanyAdmin(BaseAdmin):
    """Company Admin."""

    list_display = ("external_id", "id", "name", "is_active")
    search_fields = ("name", "external_id")
    readonly_fields = ("id", "external_id", "created_at", "updated_at", "deleted_on")


@admin.register(CompanyIndustry)
class CompanyIndustryAdmin(BaseAdmin):
    """Company Industry Admin."""

    list_display = ("id", "name")
    search_fields = ("name",)
