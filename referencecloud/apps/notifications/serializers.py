from rest_framework import serializers
from referencecloud.apps.core.serializers import BaseModelSerializer
from .models import Notification
from referencecloud.apps.company.models import Company


class NotificationSerializer(BaseModelSerializer):
    reference_page = serializers.CharField(source='reference_page.external_id')

    class Meta:
        model = Notification
        fields = ('id','read','reference_page','noti_type','description','created_at')
        read_only_field = ('id','reference_page','noti_type','description','created_at')