from referencecloud.apps.accounts.models import User
from referencecloud.apps.core.serializers import BaseModelSerializer


class UserDetailSerializer(BaseModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "profile_picture", "phone_number")
        read_only_fields = ("id",)
