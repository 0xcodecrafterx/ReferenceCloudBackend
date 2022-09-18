from django.contrib import admin

from safedelete.admin import SafeDeleteAdmin
from solo.admin import SingletonModelAdmin

from .models import DefaultImage, Settings

admin.site.register(Settings, SingletonModelAdmin)


class BaseAdmin(SafeDeleteAdmin):
    """
    Base admin class for all django admin class to inherit from.

    This is here mainly to override the delete methods, since we want to have greater
    control on how we want to delete our model instances.
    We soft delete them and their related objects.
    """

    list_filter = ("is_active",)
    readonly_fields = ("id", "external_id", "created_at")

    def delete_queryset(self, request, queryset):
        """
        Override delete_queryset to individually call delete() on each mode instance.
        This is done to ensure that model.delete() is called and django-safedelete
        marks them inactive.
        """

        for model_instance in queryset:
            model_instance.delete(user=request.user)

    def delete_model(self, request, obj):
        """
        Ensure we track which user deleted the particular instance.
        """
        obj.delete(user=request.user)


@admin.register(DefaultImage)
class DefaultImageAdmin(BaseAdmin):
    list_display = ("id", "image_type")
    list_filter = ("image_type", "is_active")
    readonly_fields = ("id", "external_id", "deleted_on", "created_at", "updated_at")
