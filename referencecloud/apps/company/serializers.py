from rest_framework import serializers
from rest_framework.serializers import ModelSerializer

from .models import Company


class CompanySerializer(ModelSerializer):
    id = serializers.UUIDField(source="external_id")

    class Meta:
        model = Company
        fields = ("id", "name", "size", "industry")
        read_only_fields = ("id",)
