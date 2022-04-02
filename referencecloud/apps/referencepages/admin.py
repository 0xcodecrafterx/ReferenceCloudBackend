from django.contrib import admin

from referencecloud.apps.core.admin import BaseAdmin

from .models import Insights, Lead, ReferencePage, ReferencePageCustomerAsset, Template


@admin.register(Template)
class TemplateAdmin(BaseAdmin):
    """Template Admin."""

    list_display = ("external_id", "name")


@admin.register(ReferencePage)
class ReferencePageAdmin(BaseAdmin):
    """ReferencePage Admin."""

    list_display = (
        "external_id",
        "name",
        "status",
        "is_active",
        "company",
    )
    list_filter = BaseAdmin.list_filter + ("status", "company")


@admin.register(Lead)
class LeadAdmin(BaseAdmin):
    """Lead Admin."""

    list_display = (
        "external_id",
        "full_name",
        "is_active",
    )
    list_select_related = ("reference_page",)


@admin.register(ReferencePageCustomerAsset)
class ReferencePageCustomerAssetAdmin(BaseAdmin):
    """ReferencePageCustomerAsset Admin."""

    list_display = (
        "external_id",
        "reference_page",
        "customer_asset",
        "is_active",
    )
    list_select_related = ("reference_page", "customer_asset")


@admin.register(Insights)
class InsightsAdmin(BaseAdmin):
    """Insights Admin."""

    list_display = (
        "reference_page",
        "page_views",
        "downloads",
    )
