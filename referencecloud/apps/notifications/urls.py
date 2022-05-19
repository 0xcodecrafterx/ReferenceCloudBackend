from django.urls import path

from .views import (
    NotificationListApiView,
    NotificationMarkReadApiView
)

urlpatterns = [
    path("", NotificationListApiView.as_view()),
    path("<uuid:id>/mark-read/", NotificationMarkReadApiView.as_view()),
]
