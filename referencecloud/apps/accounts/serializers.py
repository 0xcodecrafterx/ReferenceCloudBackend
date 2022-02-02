from dj_rest_auth.registration.serializers import RegisterSerializer

from rest_framework import serializers

from referencecloud.apps.accounts.models import User
from referencecloud.apps.core.serializers import BaseModelSerializer
from dj_rest_auth.registration.serializers import RegisterSerializer


class UserDetailSerializer(BaseModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "profile_picture", "phone_number")
        read_only_fields = ("id",)


class UserCreateSerializer(RegisterSerializer):
    first_name = serializers.CharField(allow_null=False)
    last_name = serializers.CharField(allow_null=False)

    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "email", "password1", "password2")
