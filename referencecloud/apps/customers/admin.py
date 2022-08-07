from django.contrib import admin

from referencecloud.apps.core.admin import BaseAdmin

from .models import Customer, Prospect


@admin.register(Customer)
class CustomerAdmin(BaseAdmin):
    """Customer Admin."""

    list_display = (
        "name",
        "external_id",
        "id",
        "is_active",
    )
    list_filter = ("is_active", "company")
    date_hierarchy = "created_at"
    date_hierarchy_drilldown = False
    search_fields = ("name", "external_id")
    readonly_fields = ("id", "external_id", "created_at", "updated_at", "deleted_on")


admin.site.register(Prospect)
