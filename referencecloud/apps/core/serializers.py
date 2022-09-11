from rest_framework import serializers

from referencecloud.apps.core.models import DefaultImage


class BaseModelSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source="external_id", read_only=True)


class DefaultImageSerializer(BaseModelSerializer):
    class Meta:
        model = DefaultImage
        fields = (
            "id",
            "image_file",
        )
        read_only_fields = fields
