import django_filters
from django_filters import rest_framework as filters

from .models import User


class PermissionAndRoleWiseFilter(django_filters.FilterSet):
    Permission = filters.CharFilter(field_name="groups__name", lookup_expr="icontains")
    Role = filters.CharFilter(field_name="role", lookup_expr="icontains")

    class Meta:
        model = User
        fields = ("Permission", "Role")
