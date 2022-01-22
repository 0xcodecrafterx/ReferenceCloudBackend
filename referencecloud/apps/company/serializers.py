from .models import Company
from referencecloud.apps.core.serializers import BaseModelSerializer


class CompanySerializer(BaseModelSerializer):
    class Meta:
        model = Company
        fields = ("id", "name", "size", "industry")
        read_only_fields = ("id",)
