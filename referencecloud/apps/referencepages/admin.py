from django.contrib import admin

from referencecloud.apps.core.admin import BaseAdmin

from .models import ReferencePage, Template


@admin.register(Template)
class TemplateAdmin(BaseAdmin):
    """Customer Admin."""

    list_display = ("id", "external_id")


@admin.register(ReferencePage)
class ReferencePageAdmin(BaseAdmin):
    """Customer Admin."""

    list_display = (
        "title",
        "external_id",
        "id",
        "is_active",
    )
