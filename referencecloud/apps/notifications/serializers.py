from rest_framework import serializers
from referencecloud.apps.core.serializers import BaseModelSerializer
from .models import Notification


class NotificationListSerializer(BaseModelSerializer):
    reference_page = serializers.CharField(source='reference_page.external_id')

    class Meta:
        model = Notification
        fields = ('read', 'reference_page')
