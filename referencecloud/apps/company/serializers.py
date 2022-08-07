from django.contrib.auth.models import Group

from allauth.account import app_settings as allauth_settings
from allauth.account.utils import complete_signup
from rest_framework import serializers

from referencecloud.apps.accounts.models import User
from referencecloud.apps.accounts.serializers import UserCreateSerializer
from referencecloud.apps.core.serializers import BaseModelSerializer
from referencecloud.apps.core.utils import get_company_size

from .models import Company, CompanyIndustry


class CompanyCreateSerializer(BaseModelSerializer):
    universal_id = serializers.CharField()
    industry = serializers.CharField()
    size = serializers.CharField()
    user = UserCreateSerializer(write_only=True)

    class Meta:
        model = Company

        fields = ("id", "name", "size", "industry", "universal_id", "user")

    def create(self, validated_data):
        validated_data["industry"] = CompanyIndustry.objects.get_or_create(
            name=validated_data["industry"]
        )[0]
        validated_data["size"] = get_company_size(validated_data["size"])
        user_data = validated_data.pop("user")
        instance = Company.objects.filter(
            universal_id=validated_data["universal_id"]
        ).first()
        if not instance:
            instance = super(CompanyCreateSerializer, self).create(validated_data)
        user_data.update({"company": instance})
        self.create_user(user_data)
        return instance

    def create_user(self, user_data):
        """
        Create User and Attach it to Admin Group
        """
        user_data.pop("password1")
        password2 = user_data.pop("password2")
        user_data.update({"password": password2})
        user = User.objects.create(**user_data)
        user.is_profile_complete = True
        user.set_password(password2)
        user.save()
        admin_group = Group.objects.get(name=User.UserGroups.ADMIN.label)
        admin_group.user_set.add(user)
        complete_signup(
            self.context["request"],
            user,
            allauth_settings.EMAIL_VERIFICATION,
            None,
        )

    def to_representation(self, instance):
        data = super(CompanyCreateSerializer, self).to_representation(instance)
        data["size"] = instance.get_size_display()
        return data


class CompanyRetrieveUpdateSerializer(BaseModelSerializer):
    class Meta:
        model = Company
        fields = ("id", "name", "size", "industry", "universal_id")
        read_only_fields = ("universal_id",)
