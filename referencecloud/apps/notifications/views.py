from rest_framework import generics
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.status import HTTP_204_NO_CONTENT, HTTP_404_NOT_FOUND

from referencecloud.apps.core.permissions import IsAuthenticated

from .models import Notification
from .serializers import NotificationSerializer

# Create your views here.



class NotificationListApiView(ListAPIView):

    serializer_class = NotificationSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Notification.objects.filter(
            reference_page__company_id=self.request.user.company_id,
            reference_page__created_by_id=self.request.user.id,
        ).order_by("-created_at")


class NotificationReadApiView(generics.GenericAPIView):
    """
    Api End point to mark unread notification as read
    """

    permission_classes = (IsAuthenticated,)
    serializer_class = NotificationSerializer

    def put(self, request, notification_id, *args, **kwargs):
        instance = Notification.objects.filter(
            external_id__iexact=notification_id,
            read=False,
            reference_page__company_id=self.request.user.company_id,
            reference_page__created_by_id=self.request.user.id,
        )
        if instance.exists():
            instance.update(read=True)
            return Response(status=HTTP_204_NO_CONTENT)
        else:
            return Response(status=HTTP_404_NOT_FOUND)
