from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password
from django.core.validators import EmailValidator

from allauth.account.adapter import get_adapter
from dj_rest_auth.registration.serializers import RegisterSerializer
from rest_framework import serializers

from referencecloud.apps.accounts.models import User
from referencecloud.apps.company.models import Company, CompanyIndustry
from referencecloud.apps.company.utils import get_company_size
from referencecloud.apps.core.serializers import BaseModelSerializer


class UserDetailSerializer(BaseModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "first_name",
            "email",
            "last_name",
            "profile_picture",
            "phone_number",
        )
        read_only_fields = ("id",)


class UserCreateSerializer(RegisterSerializer):
    first_name = serializers.CharField(allow_null=False)
    last_name = serializers.CharField(allow_null=False)

    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "email", "password1", "password2")


class CustomRegistrationSerializer(RegisterSerializer):
    first_name = serializers.CharField(allow_null=False)
    last_name = serializers.CharField(allow_null=False)
    group = serializers.ChoiceField(choices=User.UserGroups.choices)
    username, password1, password2 = None, None, None

    def validate(self, data):
        # overriding this data to avoid password1 key error in dj_rest_auth version 2.2.3
        # https://github.com/iMerica/dj-rest-auth/blob/master/dj_rest_auth/registration/serializers.py#L220
        return data

    def get_cleaned_data(self):
        # override this to avoid password validation error in dj_rest_authversion 2.2.3
        # https://github.com/iMerica/dj-rest-auth/blob/master/dj_rest_auth/registration/serializers.py#L240
        return {
            "username": self.validated_data.get("username", ""),
            "email": self.validated_data.get("email", ""),
            "first_name": self.validated_data.get("first_name", ""),
            "last_name": self.validated_data.get("last_name", ""),
        }

    def custom_signup(self, request, user):
        """Attaching user to group as per group recieved in api"""
        user.company = request.user.company
        group = request.data.get("group")
        admin_group = Group.objects.get(name=dict(User.UserGroups.choices).get(group))
        admin_group.user_set.add(user)
        user.is_profile_complete = True
        user.save()


class VerifyEmailUserDetailSerializer(BaseModelSerializer):
    company_creator = serializers.ReadOnlyField(source="is_company_creator")

    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "email", "company_creator")
        read_only_fields = fields


class CustomVerifyEmailSerializer(RegisterSerializer):
    first_name = serializers.CharField(allow_null=False)
    last_name = serializers.CharField(allow_null=False)
    key = serializers.CharField()
    email = None

    def get_cleaned_data(self):
        return {
            "username": self.validated_data.get("username", ""),
            "password1": self.validated_data.get("password1", ""),
            "first_name": self.validated_data.get("first_name", ""),
            "last_name": self.validated_data.get("last_name", ""),
        }

    def save(self, request):
        adapter = get_adapter()
        self.cleaned_data = self.get_cleaned_data()
        self.cleaned_data.update({"email": request.user.email})
        user = request.user
        user = adapter.save_user(request, user, self, commit=False)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    company = serializers.SerializerMethodField()
    full_name = serializers.CharField(source="get_full_name")

    class Meta:
        model = User
        fields = (
            "id",
            "first_name",
            "email",
            "last_name",
            "full_name",
            "phone_number",
            "profile_picture",
            "groups",
            "role",
            "company",
            "date_joined",
            "is_profile_complete",
            "provider_type",
        )

    def get_company(self, obj):
        company = {}
        if obj.company:
            company["id"] = obj.company.external_id
            company["name"] = obj.company.name if obj.company.name else None
            company["size"] = (
                obj.company.get_size_display() if obj.company.size else None
            )
            company["industry"] = (
                obj.company.industry.name if obj.company.industry.name else None
            )
            company["universal_id"] = (
                obj.company.universal_id if obj.company.universal_id else None
            )
            return company
        else:
            None


class UserEditSerializer(serializers.ModelSerializer):
    old_password = serializers.CharField(required=False, write_only=True)
    password = serializers.CharField(
        validators=[validate_password], required=False, write_only=True
    )
    password_conf = serializers.CharField(required=False, write_only=True)
    email = serializers.EmailField(required=False)

    class Meta:
        model = User
        fields = (
            "id",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "profile_picture",
            "groups",
            "role",
            "date_joined",
            "old_password",
            "password",
            "password_conf",
        )
        read_only_fields = (
            "id",
            "date_joined",
        )

    def validate_old_password(self, attrs):
        user_id = self.context.get("view").kwargs.get("pk")
        if attrs:
            user = User.objects.filter(id=user_id).first()
            if not user.check_password(attrs):
                raise serializers.ValidationError("Current password is not correct")
            return super(UserEditSerializer, self).validate(attrs)

    def validate(self, attrs, *args, **kwargs):
        old_password = attrs.get("old_password", None)
        password = attrs.get("password", None)
        password_conf = attrs.get("password_conf", None)
        if old_password:
            if old_password == password:
                raise serializers.ValidationError(
                    {"password": "Password can't be the same as previous"}
                )
            if not password:
                raise serializers.ValidationError({"password": "Please enter password"})
            if not password_conf:
                raise serializers.ValidationError(
                    {"password_conf": "Please enter confirm password"}
                )
            if password != password_conf:
                raise serializers.ValidationError(
                    {"password_conf": "Confirm password did not match"}
                )
            return super(UserEditSerializer, self).validate(attrs)
        return super(UserEditSerializer, self).validate(attrs)

    def update(self, instance, validated_data):
        password = validated_data.get("password", None)
        if password:
            instance = super(UserEditSerializer, self).update(instance, validated_data)
            instance.password = make_password(password)
            instance.save()
            return instance
        return super(UserEditSerializer, self).update(instance, validated_data)


class SocialMediaAuthSerializer(serializers.ModelSerializer):
    access_token = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = (
            "access_token",
            "first_name",
            "last_name",
            "email",
            "password",
            "provider_user_id",
            "provider_type",
        )
        extra_kwargs = {
            "email": {"validators": [EmailValidator], "required": True},
            "first_name": {"required": True},
            "provider_type": {"required": True},
            "provider_user_id": {"required": True},
            "password": {"write_only": False},
        }

    def validate_provider_type(self, attrs):
        if attrs == "Referencecloud":
            raise serializers.ValidationError("Please Pass right provider type")
        return super(SocialMediaAuthSerializer, self).validate(attrs)

    def create(self, validated_data):
        validated_data.pop("access_token")
        data = super(SocialMediaAuthSerializer, self).create(validated_data)
        return data


class CompanyCreateSerializer(BaseModelSerializer):
    industry = serializers.CharField()
    size = serializers.CharField()

    class Meta:
        model = Company
        fields = ("id", "name", "size", "industry", "universal_id")

    def create(self, validated_data):
        validated_data["industry"] = CompanyIndustry.objects.get_or_create(
            name=validated_data["industry"]
        )[0]
        validated_data["size"] = {value: key for key, value in Company.Size.choices}[
            validated_data["size"]
        ]
        return super(CompanyCreateSerializer, self).create(validated_data)


class UserProfileEditSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(required=True)
    company_size = serializers.CharField(required=True)
    company_industry = serializers.CharField(required=True)
    universal_id = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = (
            "id",
            "first_name",
            "last_name",
            "role",
            "is_profile_complete",
            "company_name",
            "company_size",
            "company_industry",
            "universal_id",
        )
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name": {"required": True},
        }
        read_only_fields = ("role",)

    def update(self, instance, validated_data):
        company_context_data = self.context
        company_data = {
            "name": company_context_data["company_name"],
            "size": company_context_data["company_size"],
            "industry": company_context_data["company_industry"],
            "universal_id": company_context_data["company_universal_id"],
        }
        company_industry = CompanyIndustry.objects.get_or_create(
            name=company_data["industry"]
        )[0]
        company_size = get_company_size(company_data["size"])
        company = Company.objects.filter(
            universal_id=company_data["universal_id"]
        ).first()
        if not company:
            company = Company.objects.create(
                name=company_data["name"],
                size=company_size,
                industry=company_industry,
                universal_id=company_data["universal_id"],
            )
        validated_data["company"] = company
        validated_data["is_profile_complete"] = True
        return super(UserProfileEditSerializer, self).update(instance, validated_data)


class InviteUserSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(choices=User.UserRole.choices, required=True)
    group = serializers.ChoiceField(choices=User.UserGroups.choices, required=False)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "role", "group", "password")
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name": {"required": True},
        }


class ConfirmInviteUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        validators=[validate_password], required=True, write_only=True
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "password")
        extra_kwargs = {
            "first_name": {"required": False},
            "last_name": {"required": False},
        }

    def update(self, instance, validated_data):
        first_name = validated_data.get("first_name", None)
        last_name = validated_data.get("last_name", None)
        data = super(ConfirmInviteUserSerializer, self).update(instance, validated_data)
        data.password = make_password(validated_data.get("password"))
        data.is_profile_complete = True
        data.first_name = first_name if first_name else data.first_name
        data.last_name = last_name if last_name else data.last_name
        data.save()
        return data
