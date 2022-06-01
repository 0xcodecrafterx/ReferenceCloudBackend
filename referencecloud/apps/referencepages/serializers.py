from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from referencecloud.apps.accounts.serializers import UserDetailSerializer
from referencecloud.apps.core.fields import (
    CurrentCompanyDefault,
    CustomerAssetSlugRelatedField,
    ReferencePageCustomerAssetSlugRelatedField,
    ReferencePageSlugRelatedField,
)
from referencecloud.apps.core.serializers import BaseModelSerializer
from referencecloud.apps.customerassets.models import CustomerAsset
from referencecloud.apps.customerassets.serializers import CustomerAssetDetailSerializer

from .models import Insights, Lead, ReferencePage, ReferencePageCustomerAsset, Template
from .signals import asset_attach_detach
from referencecloud.apps.customers.models import Customer
from django.db.models import Q


class ReferencePageCustomerAssetCreateSerializer(serializers.ModelSerializer):
    customer_asset = CustomerAssetSlugRelatedField(
        slug_field="external_id",
        queryset=CustomerAsset.objects.active(),
        required=True,
    )
    created_by = serializers.HiddenField(write_only=True, default=CurrentUserDefault())

    class Meta:
        model = ReferencePageCustomerAsset
        fields = ("customer_asset", "sort_order", "created_by")

    def __init__(self, *args, **kwargs):
        super(ReferencePageCustomerAssetCreateSerializer, self).__init__(
            *args, **kwargs
        )


class ReferencePageCustomerAssetAttachSerializer(serializers.ModelSerializer):
    customer_asset = CustomerAssetSlugRelatedField(
        slug_field="external_id",
        queryset=CustomerAsset.objects.active(),
        required=False,
    )
    reference_page = ReferencePageSlugRelatedField(
        slug_field="external_id",
        queryset=ReferencePage.objects.active(),
        required=False,
    )

    class Meta:
        model = ReferencePageCustomerAsset
        fields = ("customer_asset", "reference_page", "sort_order")

    def __init__(self, *args, **kwargs):
        _ = super(ReferencePageCustomerAssetAttachSerializer, self).__init__(
            *args, **kwargs
        )

    def create(self, validated_data):
        customer_asset = validated_data.get("customer_asset", None)
        reference_page = validated_data.get("reference_page", None)
        (
            referencepage_customer_asset,
            created,
        ) = ReferencePageCustomerAsset.objects.update_or_create(
            customer_asset=customer_asset,
            reference_page=reference_page,
            created_by=self.context["request"].user,
            defaults={
                "sort_order": validated_data.get("sort_order"),
                "updated_by": self.context["request"].user,
            },
        )
        asset_attach_detach.send(
            sender="customer_asset_attach", reference_page=reference_page
        )
        return referencepage_customer_asset


class ReferencePageCustomerAssetDetachSerializer(serializers.ModelSerializer):

    external_id = ReferencePageCustomerAssetSlugRelatedField(
        slug_field="external_id",
        queryset=ReferencePageCustomerAsset.objects.active(),
        required=False,
    )

    class Meta:
        model = ReferencePageCustomerAsset
        fields = ("external_id",)


class LeadSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(required=True)

    class Meta:
        model = Lead
        fields = ("first_name", "last_name", "avatar", "phone_number", "email")


class ReferencePageCreateSerializer(BaseModelSerializer):
    company = serializers.HiddenField(default=CurrentCompanyDefault())
    template = serializers.SlugRelatedField(
        slug_field="external_id",
        queryset=Template.objects.active(),
        required=True,
    )
    customer = serializers.SlugRelatedField(
        slug_field="external_id",
        queryset=Customer.objects.active(),
        required=True,
    )
    created_by = serializers.HiddenField(write_only=True, default=CurrentUserDefault())

    class Meta:
        model = ReferencePage
        fields = (
            "id",
            "template",
            "customer",
            "company",
            "created_by",
        )
        read_only_fields = ("id","company","created_by",)
    
    def create(self, validated_data):   
        validated_data['name'] = "null"
        referencepage_instance = super(ReferencePageCreateSerializer, self).create(
            validated_data
        )
        customer_data = Customer.objects.filter(external_id=referencepage_instance.customer.external_id).first()
        customerassets_data = CustomerAsset.objects.filter(Q(company__size=customer_data.company.size) & Q(company__industry=customer_data.company.industry)).order_by('-created_at')
        for asset in customerassets_data:
            ReferencePageCustomerAsset.objects.create(
                customer_asset=asset,
                reference_page=referencepage_instance,
                created_by=self.context["request"].user,
                sort_order = self.context["request"].GET.get('sort_order') if self.context["request"].GET.get('sort_order') else 1
            )
        Insights.objects.create(reference_page=referencepage_instance)
        return referencepage_instance


class ReferencePageListSerializer(BaseModelSerializer):
    prospect = serializers.SerializerMethodField()
    template = serializers.CharField(source="template.external_id")

    class Meta:
        model = ReferencePage
        fields = (
            "external_id",
            "name",
            "template",
            "prospect",
            "created_at",
        )

    def get_prospect(self, obj):
        return obj.customer.name if obj.customer else None

class ReferencePageCustomerAssetListSerializer(BaseModelSerializer):
    customer_asset = CustomerAssetDetailSerializer()

    class Meta:
        model = ReferencePageCustomerAsset
        fields = ("external_id", "customer_asset", "sort_order")


class ReferencePageDetailSerializer(BaseModelSerializer):
    prospect = serializers.SerializerMethodField()
    lead = LeadSerializer()
    creator = UserDetailSerializer(source="created_by")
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
            "prospect",
            "custom_data",
            "assets",
            "lead",
            "creator",
        )

    def get_prospect(self, obj):
        return obj.customer.name if obj.customer else None

class ReferencePageUpdateSerializer(BaseModelSerializer):
    lead = LeadSerializer(write_only=True, required=False)

    class Meta:
        model = ReferencePage
        fields = ("name", "banner_title", "banner_file", "lead")

    def update(self, instance, validated_data):
        lead = validated_data.pop("lead", {})

        referencepage_instance = super(ReferencePageUpdateSerializer, self).update(
            instance, validated_data
        )
        if lead:
            Lead.objects.filter(reference_page=referencepage_instance).update(**lead)

        return referencepage_instance


class ReferencePageInsightDetailSerializer(BaseModelSerializer):
    page_view = serializers.IntegerField(source="insights.page_views")
    downloads = serializers.IntegerField(source="insights.downloads")

    class Meta:
        model = ReferencePage
        fields = ("page_view", "downloads")


class ReferencePageShareByEmailSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)


class TemplateListSerializer(BaseModelSerializer):
    class Meta:
        model = Template
        fields = ("external_id", "name")

class ReferencePagePublishSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReferencePage
        fields = ("__all__")