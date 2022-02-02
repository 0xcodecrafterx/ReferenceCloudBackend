from django.contrib.auth.models import Group

from allauth.account import app_settings as allauth_settings
from allauth.account.utils import complete_signup

from referencecloud.apps.accounts.models import User
from referencecloud.apps.accounts.serializers import UserCreateSerializer
from referencecloud.apps.core.serializers import BaseModelSerializer
from referencecloud.apps.accounts.serializers import UserCreateSerializer
from allauth.account.utils import complete_signup
from allauth.account import app_settings as allauth_settings
from .models import Company
from django.contrib.auth.models import Group
from referencecloud.apps.accounts.models import User


class CompanyCreateSerializer(BaseModelSerializer):
    user = UserCreateSerializer(write_only=True)

    class Meta:
        model = Company

        fields = (
            "id",
            "name",
            "size",
            "industry",
            "user"
        )

    def create(self, validated_data):
        user_data = validated_data.pop("user")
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
        user.set_password(password2)
        user.save()
        admin_group = Group.objects.get(name='Admin')
        admin_group.user_set.add(user)
        reques = self.context["request"]
        complete_signup(
            reques,
            user,
            allauth_settings.EMAIL_VERIFICATION,
            None,
        )


class CompanyRetrieveUpdateSerializer(BaseModelSerializer):
    class Meta:
        model = Company
        fields = ("id", "name", "size", "industry")
