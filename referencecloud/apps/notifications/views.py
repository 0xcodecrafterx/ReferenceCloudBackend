from rest_framework.generics import ListAPIView, CreateAPIView
# Create your views here.

from .models import Notification
from .serializers import NotificationListSerializer
from referencecloud.apps.core.permissions import IsAuthenticated


class NotificationListApiView(ListAPIView):

    serializer_class = NotificationListSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Notification.objects.filter(read=False, reference_page__company_id=self.request.user.company_id)


class NotificationMarkReadApiView(CreateAPIView):
    """
    Api End point to mark unread notification as read
    """

    def post(self, *args, **kwargs):
        Notification.objects.filter(read=False, reference_page__company_id=self.request.user.company_id).update(read=True)
        return Response(status=HTTP_204_NO_CONTENT)