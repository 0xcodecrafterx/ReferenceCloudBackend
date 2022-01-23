from rest_framework import serializers
from .models import User
from common.utils import CommonUtil


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'


class UserImageuploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('profile_picture',)

    def validate_profile_picture(self, val):
        valid_image_size = CommonUtil.has_valid_image_size(val)
        if not valid_image_size:
            raise serializers.ValidationError("File Size is too big")
        return val
