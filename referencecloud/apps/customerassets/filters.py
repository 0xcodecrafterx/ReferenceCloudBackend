from django.contrib.postgres.fields import ArrayField

import django_filters
from django_filters import rest_framework as filters

from .models import CustomerAsset


class CustomerAssetFilter(django_filters.FilterSet):
    customer = filters.CharFilter(field_name="customer__name", lookup_expr="icontains")

    class Meta:
        model = CustomerAsset
        fields = ["asset_type", "customer", "tags"]
        filter_overrides = {
            ArrayField: {
                "filter_class": django_filters.CharFilter,
                "extra": lambda f: {
                    "lookup_expr": "icontains",
                },
            }
        }


class CustomerAssetCompanyFieldWiseFilter(django_filters.FilterSet):
    company_name = filters.CharFilter(
        field_name="company__name", lookup_expr="icontains"
    )
    company_size = filters.CharFilter(
        field_name="company__size", lookup_expr="icontains"
    )
    company_industry = filters.CharFilter(
        field_name="company__industry__name", lookup_expr="icontains"
    )

    class Meta:
        model = CustomerAsset
        fields = ("company_name", "company_size", "company_industry")
