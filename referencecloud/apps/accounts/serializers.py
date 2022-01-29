from rest_framework import serializers

from referencecloud.apps.accounts.models import User
from referencecloud.apps.core.serializers import BaseModelSerializer


class UserDetailSerializer(BaseModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "profile_picture", "phone_number")
        read_only_fields = ("id",)


class UserCreateSerializer(BaseModelSerializer):
    password1 = serializers.CharField(style={"input_type": "password"}, write_only=True)
    password2 = serializers.CharField(style={"input_type": "password"}, write_only=True)
    first_name = serializers.CharField(allow_null=False)
    last_name = serializers.CharField(allow_null=False)

    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "email", "password1", "password2")

    def validate_password2(self, val):
        if self.parent:
            data = self.parent.initial_data
            password1 = self.parent.initial_data.get("user", {}).get("password1")
            password2 = self.parent.initial_data.get("user", {}).get("password2")
        else:
            password1 = self.initial_data['password1']
            password2 = self.initial_data['password2']
        if None in [password1, password2]:
            raise serializers.ValidationError("Please provide password")
        if password1 != password2:
            raise serializers.ValidationError("password_mismatch")
        return val

    def validate_email(self, val):
        user = User.objects.filter(email=val).first()
        if user:
            raise serializers.ValidationError("Email Already exist")

        return val
