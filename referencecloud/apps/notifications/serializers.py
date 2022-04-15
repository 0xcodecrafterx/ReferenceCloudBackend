from rest_framework import serializers
from referencecloud.apps.core.serializers import BaseModelSerializer
from .models import Notification


class NotificationListSerializer(BaseModelSerializer):

    class Meta:
        model = Notification
        fields = ('read', 'reference_page')
