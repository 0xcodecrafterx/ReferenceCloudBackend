from rest_framework import serializers
from .models import User
from common.utils import CommonUtil
from referencecloud.apps.accounts.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'


class UserImageuploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('profile_picture',)

    def validate_profile_picture(self, val):
        if not val:
            raise serializers.ValidationError("Please provide valid file")
        valid_image_size = CommonUtil.has_valid_image_size(val)
        if not valid_image_size:
            raise serializers.ValidationError("File Size is too big")
        return val

    def create(self, validated_data):
        user_id = self.context['request'].user.id
        user = User.objects.get(id=user_id)
        image = validated_data.get('profile_picture')
        if image:
            user.profile_picture = image
            user.save()
        return user
