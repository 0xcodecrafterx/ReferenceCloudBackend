import django_filters
from django.db.models import Q

from .models import CustomerAsset
from rest_framework import filters


import django_filters as df


class InListFilter(df.Filter):
    """
    Expects a comma separated list
    filters values in list
    """
    def filter(self, qs, value):
        if value:
            return qs.filter(**{self.field_name + '__in': value.split(',')})
        return qs


class CustomerAssetSearchFilter(filters.SearchFilter):
    search_param = "tag"


class CustomerAssetFilter(django_filters.FilterSet):
    customer = InListFilter(field_name="customer__id")
    size = django_filters.CharFilter(field_name="company_size")
    type = django_filters.NumberFilter(field_name="asset_type")

    class Meta:
        model = CustomerAsset
        fields = ('customer', 'size', 'type')
