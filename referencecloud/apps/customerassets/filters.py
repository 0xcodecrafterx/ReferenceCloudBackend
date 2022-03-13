from django.contrib.postgres.fields import ArrayField

import django_filters

from .models import CustomerAsset, Logo


class CustomerAssetFilter(django_filters.FilterSet):
    class Meta:
        model = CustomerAsset
        fields = ["asset_type", "company_industry", "customer", "company_size", "tags"]
        filter_overrides = {
            ArrayField: {
                "filter_class": django_filters.CharFilter,
                "extra": lambda f: {
                    "lookup_expr": "icontains",
                },
            }
        }
