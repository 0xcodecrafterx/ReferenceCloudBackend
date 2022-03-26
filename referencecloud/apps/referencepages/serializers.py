from rest_framework import serializers

from referencecloud.apps.core.fields import CurrentCompanyDefault
from referencecloud.apps.core.serializers import BaseModelSerializer
from referencecloud.apps.customerassets.models import CustomerAsset
from referencecloud.apps.customerassets.serializers import CustomerAssetDetailSerializer

from .models import Lead, ReferencePage, ReferencePageCustomerAsset, Template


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


class LeadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead
        fields = ("first_name", "last_name", "avatar", "phone_number", "email")


class ReferencePageCreateSerializer(BaseModelSerializer):
    company = serializers.HiddenField(default=CurrentCompanyDefault())
    assets = ReferencePageCustomerAssetCreateSerializer(
        many=True, write_only=True, required=False
    )
    lead = LeadSerializer(write_only=True, required=False)
    template_id = serializers.SlugRelatedField(
        slug_field="external_id",
        queryset=Template.objects.active(),
        required=True,
    )

    class Meta:
        model = ReferencePage
        fields = (
            "name",
            "banner_title",
            "company",
            "banner_file",
            "template_id",
            "custom_data",
            "assets",
            "lead",
        )

    def create(self, validated_data):
        assets = validated_data.pop("assets", [])
        lead = validated_data.pop("lead", {})
        referencepage_instance = super(ReferencePageCreateSerializer, self).create(
            validated_data
        )
        lead.update({"reference_page": referencepage_instance})
        Lead.objects.create(**lead)
        for asset in assets:
            customer_asset = asset.get("customer_asset")
            if not customer_asset:
                continue
            sort_order = asset.get("sort_order")
            ReferencePageCustomerAsset.objects.create(
                reference_page=referencepage_instance,
                customer_asset=customer_asset,
                sort_order=sort_order,
            )

        return referencepage_instance


class ReferencePageListSerializer(BaseModelSerializer):
    prospect = serializers.SerializerMethodField()

    class Meta:
        model = ReferencePage
        fields = (
            "external_id",
            "name",
            "template_id",
            "prospect",
            "created_at",
        )

    def get_prospect(self, obj):
        return obj.lead.full_name


class ReferencePageCustomerAssetListSerializer(BaseModelSerializer):
    customer_asset = CustomerAssetDetailSerializer()

    class Meta:
        model = ReferencePageCustomerAsset
        fields = ("customer_asset", "sort_order")


class ReferencePageDetailSerializer(BaseModelSerializer):
    lead = LeadSerializer()
    assets = ReferencePageCustomerAssetListSerializer(
        many=True, source="referencepagecustomerasset_set"
    )

    class Meta:
        model = ReferencePage
        fields = (
            "external_id",
            "name",
            "banner_title",
            "banner_file",
            "template_id",
            "custom_data",
            "assets",
            "lead",
        )


class ReferencePageUpdateSerializer(BaseModelSerializer):
    assets = ReferencePageCustomerAssetCreateSerializer(
        many=True, write_only=True, required=False
    )

    class Meta:
        model = ReferencePage
        fields = ("name", "banner_title", "banner_file", "lead", "assets")

    def update(self, instance, validated_data):
        assets = validated_data.pop("assets", [])
        lead = validated_data.pop("lead", {})

        referencepage_instance = super(ReferencePageUpdateSerializer, self).update(
            instance, validated_data
        )

        if lead:
            Lead.objects.filter(reference_page=referencepage_instance).update(lead)
        if assets:
            # Marking All assets as inactive, then doing get or create, assuming user will always
            # send all the assets at one go.
            ReferencePageCustomerAsset.objects.filter(
                reference_page=referencepage_instance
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
                    reference_page=referencepage_instance,
                    customer_asset=customer_asset,
                    sort_order=sort_order,
                )
                if not attach_instance.is_active:
                    attach_instance.undelete()
        return referencepage_instance
