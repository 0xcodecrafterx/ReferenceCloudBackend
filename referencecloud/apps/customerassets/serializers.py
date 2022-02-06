from django.core.files.uploadedfile import InMemoryUploadedFile
from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from referencecloud.apps.core.fields import CurrentCompanyDefault, CustomMutlipleChoiceField
from referencecloud.apps.core.serializers import BaseModelSerializer
from referencecloud.apps.company.models import Company
from referencecloud.apps.core.validators import FileValidator

from .models import CustomerAsset, AssetThumbnails
from .utils import AssetTypeValidator


class AssetThumbnailSerializer(BaseModelSerializer):
    file = serializers.CharField()

    class Meta:
        model = AssetThumbnails
        fields = ("file",)


class CustomerAssetCreateSerializer(BaseModelSerializer):
    company = serializers.HiddenField(default=CurrentCompanyDefault())
    company_industry = CustomMutlipleChoiceField(choices=[(val, val) for val in dict(Company.Industry.choices).values()])
    company_size = serializers.ChoiceField(choices=Company.Size.choices)
    uploaded_by = serializers.HiddenField(write_only=True, default=CurrentUserDefault())
    asset_file = serializers.FileField()
    title = serializers.CharField()
    thumbnails = AssetThumbnailSerializer(read_only=True, many=True)

    def __init__(self, *args, **kwargs):
        instance = super(CustomerAssetCreateSerializer, self).__init__(*args, **kwargs)
        file_fields = self.context['request'].FILES.keys()
        if file_fields:
            field_update_dict = {
                field: serializers.FileField(write_only=True, validators=[FileValidator(allowed_extensions=['png', 'jpg'])])
                for index, field in enumerate(file_fields) if field.startswith("thumbnail")
            }
            print(field_update_dict)
            self.fields.update(**field_update_dict)
        # initializer Assettype validator as per asset_type
        if hasattr(self, 'initial_data',):
            asset_type = int(self.initial_data['asset_type'])
            self.fields['asset_file'].validators = [AssetTypeValidator(asset_type)]
        return instance

    def create(self, validated_data):
        """
        Pop thumbnails files and attach them to customer assets
        """
        validated_data_copy = validated_data.copy()
        validated_files = []
        for key, value in validated_data_copy.items():
            if isinstance(value, InMemoryUploadedFile) and key.startswith("thumbnail"):
                validated_files.append(value)
                validated_data.pop(key)
        customerasset = super().create(validated_data)
        for file in validated_files:
            AssetThumbnails.objects.create(customerasset=customerasset, file=file)
        return customerasset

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
            "thumbnails"
        )


class CompanyRetrieveUpdateDestroySerializer(BaseModelSerializer):
    class Meta:
        model = CustomerAsset
        fields = ("id", "company", "customer", "company_industry", "title", "asset_type")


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

