from django.contrib import admin

from referencecloud.apps.core.admin import BaseAdmin

from .models import ReferencePage, Template


@admin.register(Template)
class TemplateAdmin(BaseAdmin):
    """Customer Admin."""

    list_display = ("external_id", "template_name")


@admin.register(ReferencePage)
class ReferencePageAdmin(BaseAdmin):
    """Customer Admin."""

    list_display = (
        "banner_title",
        "external_id",
        "is_active",
    )
