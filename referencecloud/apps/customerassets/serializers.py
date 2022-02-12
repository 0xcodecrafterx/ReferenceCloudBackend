from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from referencecloud.apps.company.models import Company
from referencecloud.apps.core.fields import CurrentCompanyDefault
from referencecloud.apps.core.serializers import BaseModelSerializer

from .models import CaseStudy, CustomerAsset, Logo, Testimonial, UserReview, Video
from .utils import AssetTypeValidator


class CaseStudySerializer(BaseModelSerializer):
    asset_file = serializers.FileField(
        validators=[AssetTypeValidator(CustomerAsset.AssetType.CASE_STUDY)]
    )

    class Meta:
        model = CaseStudy
        fields = ("asset_file",)


class LogoSerializer(BaseModelSerializer):
    logo_file = serializers.FileField(
        validators=[AssetTypeValidator(CustomerAsset.AssetType.LOGO)]
    )

    class Meta:
        model = Logo
        fields = ("logo_file",)


class VideoSerializer(BaseModelSerializer):
    class Meta:
        model = Video
        fields = ("video_url",)


class TestimonialSerializer(BaseModelSerializer):
    class Meta:
        model = Testimonial


class UserReviewSerializer(BaseModelSerializer):
    class Meta:
        model = UserReview


def get_asset_serializer(asset_type):
    match asset_type:
        case CustomerAsset.AssetType.CASE_STUDY:
            return CaseStudySerializer
        case CustomerAsset.AssetType.LOGO:
            return LogoSerializer
        case CustomerAsset.AssetType.TESTIMONIAL:
            return TestimonialSerializer
        case CustomerAsset.AssetType.CUSTOMER_VIDEO:
            return VideoSerializer
        case CustomerAsset.AssetType.USER_REVIEW:
            return UserReviewSerializer
        case _:
            raise NotImplementedError


class CustomerAssetCreateSerializer(BaseModelSerializer):
    company = serializers.HiddenField(default=CurrentCompanyDefault())
    company_industry = serializers.ListField(
        child=serializers.ChoiceField(choices=Company.Industry.choices),
        required=False,
        allow_null=True,
    )
    company_size = serializers.ChoiceField(choices=Company.Size.choices, required=False)
    uploaded_by = serializers.HiddenField(write_only=True, default=CurrentUserDefault())
    asset_type = serializers.ChoiceField(choices=CustomerAsset.AssetType.choices)

    def __init__(self, *args, **kwargs):
        _ = super(CustomerAssetCreateSerializer, self).__init__(*args, **kwargs)
        # initializer Assettype validator as per asset_type
        if (
            hasattr(
                self,
                "initial_data",
            )
            and "asset_type"
        ):
            asset_type = int(self.initial_data["asset_type"])
            serializer = get_asset_serializer(asset_type)
            if serializer:
                self.field_type = self.Meta.model.get_asset_model(
                    asset_type
                ).__name__.lower()
                self.fields[self.field_type] = serializer()

    class Meta:
        model = CustomerAsset
        fields = (
            "id",
            "company",
            "title",
            "asset_type",
            "customer",
            "company_size",
            "company_industry",
            "uploaded_by",
        )

    def create(self, validated_data):
        asset_data = validated_data.pop(self.field_type, None)
        instance = super(CustomerAssetCreateSerializer, self).create(validated_data)
        asset_model_cls = self.Meta.model.get_asset_model(instance.asset_type)
        if asset_data:
            asset_data.update({"customer_asset": instance})
            asset_model_cls.objects.create(**asset_data)
        return instance


class CustomerAssetHistorySerializer(BaseModelSerializer):
    upload_date = serializers.CharField(source="created_date")
    upload_time = serializers.CharField(source="created_time")
    customer = serializers.CharField(source="customer.name")
    uploaded_by = serializers.CharField(source="uploaded_by.get_full_name")
    asset_type = serializers.CharField(source="get_asset_type_display")

    class Meta:
        model = CustomerAsset
        fields = ("customer", "asset_type", "uploaded_by", "upload_date", "upload_time")
        read_only_fields = fields


class CustomerAssetDetailSerializer(BaseModelSerializer):
    customer = serializers.UUIDField(source="customer.external_id")
    asset_type = serializers.CharField(source="get_asset_type_display")

    class Meta:
        model = CustomerAsset
        fields = (
            "id",
            "customer",
            "company_industry",
            "company_size",
            "asset_type",
            "asset_file",  # TODO: move this to related model with a type
        )
        read_only_fields = fields
