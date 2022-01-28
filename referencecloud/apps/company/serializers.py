from django.contrib.auth.models import Group

from rest_framework import serializers

from referencecloud.apps.accounts.models import User
from referencecloud.apps.core.serializers import BaseModelSerializer
from rest_framework import serializers
from .models import Company
from django.contrib.auth.models import Group
from referencecloud.apps.accounts.models import User


class CompanyCreateSerializer(BaseModelSerializer):
    first_name = serializers.CharField(write_only=True)
    last_name = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password1 = serializers.CharField(
        style={'input_type': 'password'},
        write_only=True
    )
    password2 = serializers.CharField(
        style={'input_type': 'password'},
        write_only=True
    )
    id = serializers.CharField(allow_null=True, source="external_id", read_only=True)

    class Meta:
        model = Company
        fields = ("id", "name", "size", "industry", "first_name", "last_name", "email", "password1", "password2")

    def create(self, validated_data):
        first_name = validated_data.pop('first_name')
        last_name = validated_data.pop('last_name')
        email = validated_data.pop('email')
        password1 = validated_data.pop("password1")
        password2 = validated_data.pop("password2")
        instance = super(CompanyCreateSerializer, self).create(validated_data)
        self.create_user(first_name=first_name, last_name=last_name, email=email, company=instance, password=password1)
        return instance

    def create_user(self, first_name, last_name, email, company, password):
        user = User.objects.create(
            first_name=first_name, last_name=last_name,
            email=email, company=company, password=password
        )
        user.set_password(password)
        user.save()
        admin_group = Group.objects.get(name='Admin')
        admin_group.user_set.add(user)

    def validate_password2(self, val):
        password1 = self.initial_data.get('password1')
        password2 = self.initial_data.get('password2')

        if password1 and password2 and password1 != password2:
            raise serializers.ValidationError('password_mismatch')

    def validate_email(self, val):
        user = User.objects.filter(email=val).first()
        print(user)
        if user:
            raise serializers.ValidationError("Email Already exist")

        return val

class CompanyRertieveUpdateSerializer(BaseModelSerializer):
    class Meta:
        model = Company
        fields = ("id", "name", "size", "industry")
        read_only_fields = ("id",)
