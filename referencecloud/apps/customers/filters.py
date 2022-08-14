from django_filters import rest_framework as filters

from .models import Customer, Prospect


class CustomerFilter(filters.FilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = Customer
        fields = ("name",)


class ProspectFilter(filters.FilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = Prospect
        fields = ("name",)


class LinkedinScapingFilter(filters.FilterSet):
    prospect_id = filters.CharFilter()
    universal_id = filters.CharFilter()

    class Meta:
        fields = (
            "prospect_id",
            "universal_id",
        )
