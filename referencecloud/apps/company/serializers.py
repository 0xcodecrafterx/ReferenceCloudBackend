from referencecloud.apps.core.serializers import BaseModelSerializer

from .models import Company


class CompanySerializer(BaseModelSerializer):
    class Meta:
        model = Company
        fields = ("id", "name", "size", "industry")
        read_only_fields = ("id",)
