from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from referencecloud.apps.core.admin import BaseAdmin

from .models import User


class MyUserAdmin(UserAdmin, BaseAdmin):

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Personal info"), {"fields": ("first_name", "last_name")}),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                    "role",
                ),
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined", "updated_at")}),
        (
            _("Profile information"),
            {
                "fields": (
                    "company",
                    "profile_picture",
                    "external_id",
                    "updated_by",
                    "is_profile_complete",
                )
            },
        ),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "password1", "password2"),
            },
        ),
    )

    list_display = (
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "company",
        "is_active",
        "role",
    )
    list_filter = ("is_staff", "is_superuser", "is_active", "groups", "company")
    search_fields = ("username", "first_name", "last_name", "email", "external_id")
    readonly_fields = ("external_id",)
    ordering = ("email",)
    filter_horizontal = (
        "groups",
        "user_permissions",
    )


admin.site.register(User, MyUserAdmin)
