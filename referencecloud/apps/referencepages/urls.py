from django.urls import path

from .views import (
    ReferencePageGenerateLinkAPIView,
    ReferencePageListCreateView,
    ReferencePageRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveUpdateDestroyAPIView.as_view()),
    path("<uuid:id>/generate-link", ReferencePageGenerateLinkAPIView.as_view()),
]
