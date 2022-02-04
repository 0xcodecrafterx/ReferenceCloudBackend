from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from referencecloud.apps.core.fields import CurrentCompanyDefault, CustomMutlipleChoiceField
from referencecloud.apps.core.serializers import BaseModelSerializer
from referencecloud.apps.company.models import Company

from .models import CustomerAsset
from .utils import AssetTypeValidator


class CustomerAssetCreateSerializer(BaseModelSerializer):
    company = serializers.HiddenField(default=CurrentCompanyDefault())
    company_industry = CustomMutlipleChoiceField(choices=Company.Industry.choices)
    company_size = serializers.ChoiceField(choices=Company.Size.choices)
    uploaded_by = serializers.HiddenField(write_only=True, default=CurrentUserDefault())
    asset_file = serializers.FileField()
    title = serializers.CharField()
    thumbnail =  serializers.FileField()

    def __init__(self, *args, **kwargs):
        instance = super(CustomerAssetCreateSerializer, self).__init__(*args, **kwargs)
        # initializer Assettype validator as per asset_type
        if hasattr(self, 'initial_data',):
            asset_type = int(self.initial_data['asset_type'])
            self.fields['asset_file'].validators = [AssetTypeValidator(asset_type)]
        return instance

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
            "asset_file",
            "title",
            "thumbnail"
        )


class CustomerAssetHistorySerializer(BaseModelSerializer):
    upload_date = serializers.CharField(source="created_date")
    upload_time = serializers.CharField(source="created_time")
    customer = serializers.CharField(source="customer.name")
    uploaded_by = serializers.CharField(source="uploaded_by.get_full_name")
    asset_type = serializers.CharField(source="get_asset_type_display")

    class Meta:
        model = CustomerAsset
        fields = (
            "customer",
            "asset_type",
            "uploaded_by",
            "upload_date",
            "upload_time"
        )
