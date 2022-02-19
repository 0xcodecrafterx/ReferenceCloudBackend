from django.contrib import admin

from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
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
    readonly_fields = (
        "id",
        "external_id",
        "created_at",
        "updated_at",
        "deleted_on"
    )
