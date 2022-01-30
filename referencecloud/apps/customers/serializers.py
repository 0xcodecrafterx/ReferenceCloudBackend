from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from referencecloud.apps.core.fields import CurrentCompanyDefault
from referencecloud.apps.core.serializers import BaseModelSerializer

from .models import Customer


class CustomerCreateSerializer(BaseModelSerializer):
    company = serializers.HiddenField(default=CurrentCompanyDefault())
    created_by = serializers.HiddenField(write_only=True, default=CurrentUserDefault())
    updated_by = serializers.HiddenField(write_only=True, default=CurrentUserDefault())

    class Meta:
        model = Customer
        fields = (
            "id",
            "name",
            "company",
            "created_by",
            "updated_by",
        )
