from django.contrib import admin

from .models import (
    CaseStudy,
    CustomerAsset,
    Logo,
    Testimonial,
    Thumbnail,
    UserReview,
    Video,
)


@admin.register(CustomerAsset)
class CustomerAssetAdmin(admin.ModelAdmin):
    """CustomerAsset Admin."""

    list_display = ("external_id", "id", "is_active", "get_asset_type_display")
    list_filter = ("is_active", "company", "asset_type")
    date_hierarchy = "created_at"
    date_hierarchy_drilldown = False
    search_fields = ("external_id", "customer", "uploaded_by", "updated_by")
    list_select_related = ("customer", "company", "uploaded_by", "updated_by")
    readonly_fields = (
        "id",
        "external_id",
        "created_at",
        "updated_at",
    )


@admin.register(CaseStudy)
class CaseStudyAdmin(admin.ModelAdmin):
    list_display = ("id",)
    list_filter = ("customer_asset__is_active", "customer_asset__company")
    search_fields = (
        "customer_asset",
        "customer_asset__customer__name",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    list_select_related = (
        "customer_asset",
        "customer_asset__customer",
        "customer_asset__company",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    readonly_fields = ("id",)


@admin.register(Logo)
class LogoAdmin(admin.ModelAdmin):
    list_display = ("id",)
    list_filter = ("customer_asset__is_active", "customer_asset__company")
    search_fields = (
        "customer_asset",
        "customer_asset__customer__name",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    list_select_related = (
        "customer_asset",
        "customer_asset__customer",
        "customer_asset__company",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    readonly_fields = ("id",)


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("id",)
    list_filter = ("customer_asset__is_active", "customer_asset__company")
    search_fields = (
        "customer_asset",
        "customer_asset__customer__name",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    list_select_related = (
        "customer_asset",
        "customer_asset__customer",
        "customer_asset__company",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    readonly_fields = ("id",)


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("id",)
    list_filter = ("customer_asset__is_active", "customer_asset__company")
    search_fields = (
        "customer_asset",
        "customer_asset__customer__name",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    list_select_related = (
        "customer_asset",
        "customer_asset__customer",
        "customer_asset__company",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    readonly_fields = ("id",)


@admin.register(UserReview)
class UserReviewAdmin(admin.ModelAdmin):
    list_display = ("id",)
    list_filter = ("customer_asset__is_active", "customer_asset__company")
    search_fields = (
        "customer_asset",
        "customer_asset__customer__name",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    list_select_related = (
        "customer_asset",
        "customer_asset__customer",
        "customer_asset__company",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    readonly_fields = ("id",)


@admin.register(Thumbnail)
class ThumbnailAdmin(admin.ModelAdmin):
    list_display = ("id",)
    list_filter = ("customer_asset__is_active", "customer_asset__company")
    search_fields = (
        "customer_asset",
        "customer_asset__customer__name",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    list_select_related = (
        "customer_asset",
        "customer_asset__customer",
        "customer_asset__company",
        "customer_asset__uploaded_by",
        "customer_asset__updated_by",
    )
    readonly_fields = ("id",)
