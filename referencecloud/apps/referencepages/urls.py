from django.urls import path

from .views import ReferencePageListCreateView, ReferencePageRetrieveAPIView

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveAPIView.as_view()),
]
