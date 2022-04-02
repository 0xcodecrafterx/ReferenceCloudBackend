from django.urls import path

from .views import (
    ReferencePageInsightRetrieveAPIView,
    ReferencePageListCreateView,
    ReferencePageRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path("", ReferencePageListCreateView.as_view()),
    path("<uuid:id>/", ReferencePageRetrieveUpdateDestroyAPIView.as_view()),
    path("<uuid:id>/insights/", ReferencePageInsightRetrieveAPIView.as_view()),
]
