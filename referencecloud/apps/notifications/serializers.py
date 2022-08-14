from inflection import re
from rest_framework import serializers

from referencecloud.apps.company.models import Company
from referencecloud.apps.core.serializers import BaseModelSerializer

from .models import Notification


class NotificationSerializer(BaseModelSerializer):
    reference_page = serializers.SerializerMethodField()
    customer_asset = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = (
            "id",
            "read",
            "reference_page",
            "customer_asset",
            "noti_type",
            "description",
            "created_at",
        )
        read_only_field = (
            "id",
            "reference_page",
            "customer_asset",
            "noti_type",
            "description",
            "created_at",
        )

    def get_reference_page(self, obj):
        return obj.reference_page.external_id if obj.reference_page else None

    def get_customer_asset(self, obj):
        return obj.customer_asset.external_id if obj.customer_asset else None
