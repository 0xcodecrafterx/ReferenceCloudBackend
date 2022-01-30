from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from referencecloud.apps.core.fields import CurrentCompanyDefault, CustomMutlipleChoiceField
from referencecloud.apps.core.serializers import BaseModelSerializer

from .models import CustomerAsset
from referencecloud.apps.company.models import Company


class CustomerAssetCreateSerializer(BaseModelSerializer):
    company = serializers.HiddenField(default=CurrentCompanyDefault())
    company_industry = CustomMutlipleChoiceField(choices=Company.Industry.choices)
    company_size = serializers.ChoiceField(choices=Company.Size.choices)
    uploaded_by = serializers.HiddenField(write_only=True, default=CurrentUserDefault())

    class Meta:
        model = CustomerAsset
        fields = (
            "id",
            "company",
            "asset_type",
            "customer",
            "company_size",
            "company_industry",
            "uploaded_by",
            "asset_file"
        )
