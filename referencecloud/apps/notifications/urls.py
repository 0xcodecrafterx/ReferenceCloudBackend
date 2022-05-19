from django.urls import path

from .views import (
    NotificationListApiView,
    NotificationReadApiView
)

urlpatterns = [
    path("", NotificationListApiView.as_view()),
    path("<uuid:id>/read/", NotificationReadApiView.as_view()),
]
