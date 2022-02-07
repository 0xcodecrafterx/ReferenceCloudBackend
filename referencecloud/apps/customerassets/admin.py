from django.contrib import admin

from .models import CustomerAsset


@admin.register(CustomerAsset)
class CustomerAssetAdmin(admin.ModelAdmin):
    """CustomerAsset Admin."""

    list_display = ("external_id", "id", "is_active")
    list_filter = ("is_active", "company")
    search_fields = ("external_id", "customer", "uploaded_by", "updated_by")
    list_select_related = ("customer", "company", "uploaded_by")
    readonly_fields = (
        "id",
        "external_id",
        "created_at",
        "updated_at",
    )
