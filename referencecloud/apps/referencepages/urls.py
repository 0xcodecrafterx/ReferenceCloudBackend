from django.urls import path

from .views import (
    ReferencePageListCreateView,
    ReferencePageRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveUpdateDestroyAPIView.as_view()),
]
