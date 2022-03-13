from rest_framework import serializers


class BaseModelSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source="external_id", read_only=True)
