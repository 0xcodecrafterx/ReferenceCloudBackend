from rest_framework import serializers

from referencecloud.apps.core.serializers import BaseModelSerializer
from referencecloud.apps.customerassets.models import Logo


class LogoSearchSerializer(BaseModelSerializer):

    customer = serializers.CharField(source="customer_asset.customer.name", read_only=True)

    class Meta:
        model = Logo
        fields = ('customer', 'logo_file', 'external_id')
