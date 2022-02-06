import django_filters
from django.db.models import Q

from .models import CustomerAsset
from rest_framework import filters


class CustomerAssetSearchFilter(filters.SearchFilter):
    search_param = "tag"


class CustomerAssetFilter(django_filters.FilterSet):
    customer = django_filters.CharFilter(field_name="customer__name")

    class Meta:
        model = CustomerAsset
        fields = ('customer', 'company_size')
