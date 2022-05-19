from rest_framework.generics import ListAPIView
from rest_framework.status import HTTP_204_NO_CONTENT
from rest_framework.response import Response
from rest_framework import generics

# Create your views here.

from .models import Notification
from .serializers import NotificationListSerializer
from referencecloud.apps.core.permissions import IsAuthenticated

class NotificationListApiView(ListAPIView):

    serializer_class = NotificationListSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Notification.objects.filter(read=False, reference_page__company_id=self.request.user.company_id, reference_page__created_by_id=self.request.user.id)


class NotificationMarkReadApiView(generics.UpdateAPIView):
    """
    Api End point to mark unread notification as read
    """
    permission_classes = (IsAuthenticated,)

    def put(self,request, id ,*args, **kwargs):
        instance = Notification.objects.filter(external_id=id, read=False, reference_page__company_id=self.request.user.company_id, reference_page__created_by_id=self.request.user.id)
        instance.update(
            read = True
        )
        return Response(status=HTTP_204_NO_CONTENT)
