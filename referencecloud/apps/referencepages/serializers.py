from rest_framework import serializers

from referencecloud.apps.core.fields import CurrentCompanyDefault
from referencecloud.apps.core.serializers import BaseModelSerializer
from referencecloud.apps.customerassets.models import CustomerAsset
from referencecloud.apps.customerassets.serializers import CustomerAssetDetailSerializer

from .models import (
    ReferencePage,
    ReferencePageCustomerAsset,
    ReferencePageLead,
    Template,
)


class ReferencePageCustomerAssetCreateSerializer(serializers.ModelSerializer):
    customer_asset = serializers.SlugRelatedField(
        slug_field="external_id",
        queryset=CustomerAsset.objects.active(),
        required=False,
    )

    class Meta:
        model = ReferencePageCustomerAsset
        fields = ("customer_asset", "sort_order")

    def __init__(self, *args, **kwargs):
        _ = super(ReferencePageCustomerAssetCreateSerializer, self).__init__(
            *args, **kwargs
        )
        if hasattr(self, "initial_data"):
            self.fields["customer_asset"].queryset = self.context[
                "view"
            ].request.user.company.company_assets.active()


class ReferencePageLeadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReferencePageLead
        fields = ("first_name", "last_name", "avatar", "phone_number")


class ReferencePageCreateSerializer(BaseModelSerializer):
    company = serializers.HiddenField(default=CurrentCompanyDefault())
    assets = ReferencePageCustomerAssetCreateSerializer(
        many=True, write_only=True, required=False
    )
    lead_info = ReferencePageLeadSerializer(write_only=True, required=False)
    template_id = serializers.SlugRelatedField(
        slug_field="external_id",
        queryset=Template.objects.active(),
        required=True,
    )

    class Meta:
        model = ReferencePage
        fields = (
            "title",
            "company",
            "banner_file",
            "template_id",
            "custom_data",
            "assets",
            "lead_info",
        )

    def create(self, validated_data):
        assets = validated_data.pop("assets", [])
        lead_info = validated_data.pop("lead_info", {})
        referencepage_instance = super(ReferencePageCreateSerializer, self).create(
            validated_data
        )
        lead_info.update({"referencepage": referencepage_instance})
        ReferencePageLead.objects.create(**lead_info)
        for asset in assets:
            customer_asset = asset.get("customer_asset")
            if not customer_asset:
                continue
            sort_order = asset.get("sort_order")
            ReferencePageCustomerAsset.objects.create(
                referencepage=referencepage_instance,
                customer_asset=customer_asset,
                sort_order=sort_order,
            )

        return referencepage_instance


class ReferencePageListSerializer(BaseModelSerializer):
    prospect = serializers.SerializerMethodField()

    class Meta:
        model = ReferencePage
        fields = ("external_id", "title", "template_id", "prospect", "created_at")

    def get_prospect(self, obj):
        return obj.lead_info.full_name


class ReferencePageCustomerAssetListSerializer(BaseModelSerializer):
    customer_asset = CustomerAssetDetailSerializer()

    class Meta:
        model = ReferencePageCustomerAsset
        fields = ("customer_asset", "sort_order")


class ReferencePageDetailSerializer(BaseModelSerializer):
    lead_info = ReferencePageLeadSerializer()
    assets = ReferencePageCustomerAssetListSerializer(
        many=True, source="reference_customer_assets"
    )

    class Meta:
        model = ReferencePage
        fields = (
            "external_id",
            "title",
            "banner_file",
            "template_id",
            "custom_data",
            "assets",
            "lead_info",
        )


class ReferencePageUpdateSerializer(BaseModelSerializer):
    assets = ReferencePageCustomerAssetCreateSerializer(
        many=True, write_only=True, required=False
    )

    class Meta:
        model = ReferencePage
        fields = ("title", "banner_file", "lead_info", "assets")

    def update(self, instance, validated_data):
        assets = validated_data.pop("assets", [])
        lead_info = validated_data.pop("lead_info", {})

        referencepage_instance = super(ReferencePageUpdateSerializer, self).update(
            instance, validated_data
        )

        if lead_info:
            ReferencePageLead.objects.filter(
                referencepage=referencepage_instance
            ).update(lead_info)
        if assets:
            # Marking All assets as inactive, then doing get or create, assuming user will always
            # send all the assets at one go.
            ReferencePageCustomerAsset.objects.filter(
                referencepage=referencepage_instance
            ).delete()
            for asset in assets:
                customer_asset = asset.get("customer_asset")
                if not customer_asset:
                    continue
                sort_order = asset.get("sort_order")
                (
                    attach_instance,
                    created,
                ) = ReferencePageCustomerAsset.objects.get_or_create(
                    referencepage=referencepage_instance,
                    customer_asset=customer_asset,
                    sort_order=sort_order,
                )
                if not attach_instance.is_active:
                    attach_instance.undelete()
        return referencepage_instance
