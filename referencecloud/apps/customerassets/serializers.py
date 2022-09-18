from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault, UUIDField

from referencecloud.apps.company.models import Company, CompanyIndustry
from referencecloud.apps.core.serializers import BaseModelSerializer
from referencecloud.apps.customers.models import Customer

from ..company.utils import get_company_size
from ..core.fields import ExternalIdPrimaryKeyRelatedField
from ..core.models import DefaultImage
from .models import (
    CaseStudy,
    CustomerAsset,
    Logo,
    Testimonial,
    Thumbnail,
    UserReview,
    Video,
)
from .validators import VideoAssetValidator


class CaseStudySerializer(BaseModelSerializer):
    class Meta:
        model = CaseStudy
        fields = ("asset_file",)


class LogoSerializer(BaseModelSerializer):
    logo_id = serializers.SerializerMethodField()

    class Meta:
        model = Logo
        fields = (
            "logo_id",
            "logo_file",
            "is_default",
        )
        read_only_fields = ("logo_id",)

    def get_logo_id(self, obj):
        return obj.external_id


class LogoSearchSerializer(LogoSerializer):
    name = serializers.CharField(source="customer_asset.title", read_only=True)

    class Meta(LogoSerializer.Meta):
        fields = ("logo_file", "external_id", "name", "is_default")


class VideoSerializer(BaseModelSerializer):
    class Meta:
        model = Video
        fields = ("video_url", "video_file")
        validators = [VideoAssetValidator()]


class TestimonialSerializer(BaseModelSerializer):
    reviewer = serializers.CharField(required=True)
    display_logo = serializers.SlugRelatedField(
        slug_field="external_id",
        queryset=Logo.objects.all(),
        required=False,
        write_only=True,
    )
    logo = serializers.SerializerMethodField()

    class Meta:
        model = Testimonial
        fields = (
            "content",
            "reviewer",
            "display_logo",
            "logo",
            "reviewer_job_title",
            "reviewer_image",
        )

    def __init__(self, *args, **kwargs):
        _ = super(TestimonialSerializer, self).__init__(*args, **kwargs)
        if hasattr(self, "initial_data"):
            user = self.context["view"].request.user
            self.fields["display_logo"].queryset = Logo.objects.filter(
                customer_asset__uploaded_by=user, customer_asset__is_active=True
            )

    def get_logo(self, obj):
        return LogoSearchSerializer(
            obj.display_logo, context={"request": self.context["request"]}
        ).data


class UserReviewSerializer(BaseModelSerializer):
    reviewer = serializers.CharField(required=True)
    rating = serializers.ChoiceField(choices=UserReview.Rating.choices)

    class Meta:
        model = UserReview
        fields = ("content", "reviewer", "rating")


class ThumbnailSerializer(BaseModelSerializer):
    class Meta:
        model = Thumbnail
        fields = ("file",)


def get_asset_type_serializer(asset_type: CustomerAsset.AssetType.choices):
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
    company_name = serializers.CharField()
    title = serializers.CharField(required=True)
    company_size = serializers.CharField()
    company_industry = serializers.CharField()
    universal_id = serializers.CharField()
    uploaded_by = serializers.HiddenField(write_only=True, default=CurrentUserDefault())
    thumbnails = ThumbnailSerializer(many=True, required=False)
    customer = serializers.SlugRelatedField(
        slug_field="external_id", queryset=Customer.objects.active(), required=False
    )
    default_thumbnail = ExternalIdPrimaryKeyRelatedField(
        queryset=DefaultImage.objects.filter(
            image_type=DefaultImage.ImageType.THUMBNAIL
        ).all(),
        required=False,
    )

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
            asset_type = int(self.initial_data.get("asset_type", 1))
            serializer_cls = (
                get_asset_type_serializer(asset_type) if asset_type else None
            )
            if serializer_cls:
                self.asset_type_field = self.Meta.model.get_asset_model(
                    asset_type
                ).customer_asset.field.related_query_name()
                if asset_type == self.Meta.model.AssetType.LOGO:
                    serializer = serializer_cls(many=True)
                else:
                    serializer = serializer_cls(
                        context=self.context, data=self.initial_data
                    )
                # add the field and its respective nested serializer to list of fields
                self.fields[self.asset_type_field] = serializer
                self.fields["customer"].queryset = self.context[
                    "view"
                ].request.user.company.customers.active()

    class Meta:
        model = CustomerAsset
        fields = (
            "id",
            "company",
            "title",
            "asset_type",
            "customer",
            "company_name",
            "company_size",
            "company_industry",
            "universal_id",
            "uploaded_by",
            "thumbnails",
            "tags",
            "default_thumbnail",
        )

    def create(self, validated_data):
        asset_type_data = validated_data.pop(self.asset_type_field, None)
        thumbnails = validated_data.pop("thumbnails", None)
        default_thumbnail = validated_data.pop("default_thumbnail", None)
        company_size = validated_data.pop("company_size")
        company_name = validated_data.pop("company_name")
        company_industry = validated_data.pop("company_industry")
        universal_id = validated_data.pop("universal_id")
        company_industry = CompanyIndustry.objects.get_or_create(name=company_industry)[
            0
        ]
        company_size = get_company_size(company_size)
        company = Company.objects.filter(universal_id=universal_id).first()
        if not company:
            company = Company.objects.create(
                name=company_name,
                size=company_size,
                industry=company_industry,
                universal_id=universal_id,
            )
        customer_asset_instance = CustomerAsset.objects.create(
            company=company,
            title=validated_data["title"],
            asset_type=validated_data["asset_type"],
            customer=validated_data["customer"]
            if "customer" in validated_data
            else None,
            uploaded_by=self.context["request"].user,
        )

        if thumbnails:
            for thumbnail in thumbnails:
                thumbnail.update({"customer_asset": customer_asset_instance})
                Thumbnail.objects.create(**thumbnail)

        if default_thumbnail:
            Thumbnail(
                file=default_thumbnail.image_file,
                customer_asset=customer_asset_instance,
            ).save()

        # till this point all serializer validations have already been run
        if asset_type_data:
            customer_asset_instance.create_asset_type_instance(asset_type_data)
        customer_asset_instance.generate_thumbnails()
        return customer_asset_instance


class CustomerAssetListSerializer(BaseModelSerializer):
    customer = serializers.CharField(source="customer.name", read_only=True)
    asset_type = serializers.CharField(source="get_asset_type_display")
    asset_data = serializers.SerializerMethodField()
    thumbnails = ThumbnailSerializer(many=True)

    class Meta:
        model = CustomerAsset
        fields = (
            "id",
            "title",
            "asset_type",
            "customer",
            "company_name",
            "universal_id",
            "company_size",
            "company_industry",
            "asset_data",
            "thumbnails",
            "tags",
        )

    def get_asset_data(self, obj):
        serializer_cls = get_asset_type_serializer(obj.asset_type)
        asset_type_data = obj.get_asset_instance()
        if obj.asset_type == self.Meta.model.AssetType.LOGO:
            asset_data = serializer_cls(
                asset_type_data, many=True, context=self.context
            ).data
        else:
            asset_data = serializer_cls(asset_type_data, context=self.context).data

        return asset_data

    def to_representation(self, instance):
        """
        Changing key for to name asset_data field as per data type
        """
        obj = super(CustomerAssetListSerializer, self).to_representation(instance)
        asset_type_field = self.Meta.model.get_asset_model(
            instance.asset_type
        ).customer_asset.field.related_query_name()
        data = obj.pop("asset_data")
        obj[asset_type_field] = data
        return obj


class CustomerAssetHistorySerializer(BaseModelSerializer):
    upload_date = serializers.CharField(source="created_date")
    upload_time = serializers.CharField(source="created_time")
    customer = serializers.CharField(source="company.name")
    uploaded_by = serializers.CharField(source="uploaded_by.get_full_name")
    asset_type = serializers.CharField(source="get_asset_type_display")

    class Meta:
        model = CustomerAsset
        fields = (
            "customer",
            "external_id",
            "asset_type",
            "uploaded_by",
            "upload_date",
            "upload_time",
        )
        read_only_fields = fields


class CustomerAssetDetailSerializer(CustomerAssetListSerializer):
    pass


class CustomerAssetUpdateSerializer(BaseModelSerializer):
    company_name = serializers.CharField()
    company_size = serializers.CharField()
    company_industry = serializers.CharField()
    universal_id = serializers.CharField()
    customer = serializers.SlugRelatedField(
        slug_field="external_id", queryset=Customer.objects.active(), required=False
    )
    thumbnails = ThumbnailSerializer(many=True, required=False)

    def __init__(self, *args, **kwargs):
        _ = super(CustomerAssetUpdateSerializer, self).__init__(*args, **kwargs)

        if hasattr(self, "initial_data"):
            self.fields["customer"].queryset = self.context[
                "view"
            ].request.user.company.customers.active()

            asset_type = self.instance.asset_type
            self.asset_type_field = self.Meta.model.get_asset_model(
                asset_type
            ).customer_asset.field.related_query_name()
            serializer_cls = get_asset_type_serializer(asset_type)
            if asset_type == self.Meta.model.AssetType.LOGO:
                serializer = serializer_cls(many=True)
            else:
                serializer = serializer_cls(
                    context=self.context, data=self.initial_data
                )
            self.fields[self.asset_type_field] = serializer

    class Meta:
        model = CustomerAsset
        fields = (
            "customer",
            "tags",
            "title",
            "thumbnails",
            "company_name",
            "company_size",
            "company_industry",
            "universal_id",
        )

    def update(self, instance, validated_data):
        thumbnails = validated_data.pop("thumbnails", None)
        # Currently this logic assumes we only have single thumbnail and it replaces that thumbbail
        # with the new one.
        company_size = validated_data.pop("company_size", None)
        company_name = validated_data.pop("company_name", None)
        company_industry = validated_data.pop("company_industry", None)
        universal_id = validated_data.pop("universal_id", None)
        if company_industry:
            company_industry = CompanyIndustry.objects.get_or_create(
                name=company_industry
            )[0]
        if company_size:
            company_size = get_company_size(company_size)
        company = Company.objects.filter(universal_id=universal_id).first()
        if company:
            company.name = company_name if company_name else company.name
            company.size = company_size if company_size else company.size
            company.industry = (
                company_industry if company_industry else company.industry
            )
            company.universal_id = (
                universal_id if universal_id else company.universal_id
            )
            company.save()
        else:
            company = Company.objects.create(
                name=company_name,
                size=company_size,
                industry=company_industry,
                universal_id=universal_id,
            )

        asset_type_data = validated_data.pop(self.asset_type_field, None)
        validated_data.update({"company": company})
        customer_asset_instance = super(CustomerAssetUpdateSerializer, self).update(
            instance, validated_data
        )
        user = self.context["request"].user
        logo_id = self.context["request"].GET.get("logo_id")

        if thumbnails:
            thumbnail_instance = Thumbnail.objects.filter(customer_asset=instance)
            if thumbnail_instance.exists():
                thumbnail_instance.delete()
            for thumbnail in thumbnails:
                thumbnail.update({"customer_asset": instance})
                Thumbnail.objects.create(**thumbnail)
                # till this point all serializer validations have already been run
        if asset_type_data:
            customer_asset_instance.update_asset_type_instance(asset_type_data, logo_id)
        return customer_asset_instance


class CustomerAssetSearchSerializer(BaseModelSerializer):
    customer = serializers.CharField(source="customer.name", default="")
    company_size = serializers.CharField()
    company_industry = serializers.CharField()
    thumbnails = serializers.SerializerMethodField()

    def get_thumbnails(self, instance):
        return ThumbnailSerializer(instance.thumbnails.first()).data

    class Meta:
        model = CustomerAsset
        fields = (
            "customer",
            "company_industry",
            "company_size",
            "title",
            "thumbnails",
        )
        read_only_fields = fields
