from rest_framework import serializers

from referencecloud.apps.customerassets.models import Logo


class BaseModelSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source="external_id", read_only=True)


class LogoSearchSerializer(BaseModelSerializer):

    customer = serializers.CharField(source="customer_asset.customer.name", read_only=True)

    class Meta:
        model = Logo
        fields = ('customer', 'logo_file', 'external_id')
